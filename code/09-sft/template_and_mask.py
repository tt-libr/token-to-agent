"""09｜SFT 与对话模板 配套代码（选读）：对话模板长什么样，损失掩码遮掉了什么

  1. 对话模板：一条两轮的书店对话，套上 Qwen 的模板后变成一段什么样的文字
  2. 特殊 token：<|im_start|>、<|im_end|> 在词表里的编号
  3. 损失掩码：用 Qwen2.5-1.5B-Instruct 给这段文字的每个位置算损失，
     看"全部都算"和"只算回答"差多少
  4. 基座模型和指令模型里，<|im_start|>、<|im_end|> 这两个 token 的向量分不分得开

安装：uv pip install torch transformers
运行：python code/09-sft/template_and_mask.py
（第一次运行会下载两个模型，共约 6 GB；CPU 上跑完约 1 分钟）
"""
import unicodedata

import torch
import torch.nn.functional as F
from huggingface_hub import hf_hub_download
from safetensors import safe_open
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(MODEL)

# 一条 SFT 训练数据：两轮对话，回答是事先写好的"标准回答"
messages = [
    {"role": "system", "content": "你是街角书店的店员，回答要简短。"},
    {"role": "user", "content": "有没有像《三体》这样的科幻小说？"},
    {"role": "assistant", "content": "有，推荐《球状闪电》，也是刘慈欣写的。"},
    {"role": "user", "content": "店里有货吗？"},
    {"role": "assistant", "content": "有，还剩最后一本。"},
]


# ===== 1. 对话模板 =====
print("=== 1. 套上模板以后，交给模型的文字 ===")
text = tokenizer.apply_chat_template(messages, tokenize=False)
print(text)


# ===== 2. 特殊 token =====
print("=== 2. 特殊 token 的编号 ===")
for t in ["<|im_start|>", "<|im_end|>"]:
    print(f"{t}  编号 {tokenizer.convert_tokens_to_ids(t)}")
print(f"词表一共 {len(tokenizer)} 个 token\n")


# ===== 3. 损失掩码 =====
# 先找出哪些 token 属于"助手的回答"：逐轮套模板，看每轮回答在整段文字里从哪到哪。
# 回答本身 + 末尾的 <|im_end|> 算损失，其余（系统提示词、用户的话、模板标记）都遮掉。
ids = tokenizer.apply_chat_template(messages, return_dict=True)["input_ids"]
is_answer = [False] * len(ids)
for i, msg in enumerate(messages):
    if msg["role"] != "assistant":
        continue
    # 拼到这轮回答之前（含 <|im_start|>assistant\n）有多长，拼到这轮回答之后有多长
    start = len(tokenizer.apply_chat_template(messages[:i], add_generation_prompt=True,
                                              return_dict=True)["input_ids"])
    end = len(tokenizer.apply_chat_template(messages[:i + 1], return_dict=True)["input_ids"])
    for j in range(start, end - 1):          # end-1 处是 <|im_end|> 后面的换行，不算
        is_answer[j] = True

model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).eval()
x = torch.tensor([ids])
with torch.no_grad():
    logits = model(x).logits[0]
# 第 p 个位置看到前 p+1 个 token，猜第 p+1 个；损失 = -ln(猜中正确 token 的可能性)
losses = F.cross_entropy(logits[:-1], x[0, 1:], reduction="none")

# labels 写法：正确答案是 -100 的位置，交叉熵直接跳过（这就是 SFT 里的损失掩码）
not_answer = torch.tensor([not a for a in is_answer])
labels = x[0].clone()                      # 每个位置的正确答案
labels[not_answer] = -100                  # 不属于回答的位置全部遮掉
masked = F.cross_entropy(logits[:-1], labels[1:], ignore_index=-100)

def pad(s, width):
    """按显示宽度补空格：中文字占两格，英文占一格，这样表格才对得齐"""
    shown = sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)
    return s + " " * max(width - shown, 0)


print("=== 3. 每个位置的损失（✓ 算损失，✗ 遮掉）===")
print(f"位置  {pad('看到的', 14)}{pad('要猜的', 14)}  损失  算不算")
for p in range(len(ids) - 1):
    seen = repr(tokenizer.decode([ids[p]]))[1:-1]
    target = repr(tokenizer.decode([ids[p + 1]]))[1:-1]
    mark = "✓" if is_answer[p + 1] else "✗"
    print(f" {p:>2}   {pad(seen, 14)}{pad(target, 14)}{losses[p].item():6.2f}    {mark}")

n_answer = sum(is_answer[1:])
print(f"\n不加掩码：{len(ids) - 1} 个位置都算，平均损失 {losses.mean().item():.2f}")
print(f"加掩码：只算回答的 {n_answer} 个位置，平均损失 {masked.item():.2f}")
rest = [losses[p].item() for p in range(len(ids) - 1) if not is_answer[p + 1]]
print(f"（被遮掉的 {len(rest)} 个位置，平均损失 {sum(rest) / len(rest):.2f}）")


# ===== 4. 两个特殊 token 的向量 =====
# 只读 embedding 表这一张，不用把整个模型加载进来。
# 两个向量方向完全相同时余弦相似度是 1，说明模型分不清这两个 token。
print("\n=== 4. <|im_start|> 和 <|im_end|> 的向量有多像 ===")
start_id, end_id = (tokenizer.convert_tokens_to_ids(t) for t in ["<|im_start|>", "<|im_end|>"])
for name in ["Qwen/Qwen2.5-1.5B", "Qwen/Qwen2.5-1.5B-Instruct"]:
    with safe_open(hf_hub_download(name, "model.safetensors"), "pt") as f:
        emb = f.get_tensor("model.embed_tokens.weight").float()
    a, b = emb[start_id], emb[end_id]
    cos = F.cosine_similarity(a, b, dim=0).item()
    print(f"{name:<28} 余弦相似度 {cos:.4f}，1536 个数里相差最大的一个差 {(a - b).abs().max().item():.5f}")
