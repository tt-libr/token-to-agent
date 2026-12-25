"""04｜模型怎么"学" 配套代码（选读）：同一个模型结构，参数是随机数和训练好时差多少

用开源模型 Qwen2.5-0.5B（基座版，只会接着往下写）：
  1. 参数全是随机数 vs 训练好的参数，各接一句话，写到第一个标点为止
  2. 拿一句话当考题，算两个模型给每个"正确答案"的可能性，以及平均损失
  3. 训练好的模型在「《三体》是刘慈欣写的」后面，可能性表的前 3 名

安装：uv pip install torch transformers
运行：python code/04-learning/random_vs_trained.py
第一次运行会下载约 1GB 的模型；国内下载慢，可以先执行 export HF_ENDPOINT=https://hf-mirror.com
"""
import torch
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-0.5B"
tokenizer = AutoTokenizer.from_pretrained(MODEL)

trained = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).eval()
torch.manual_seed(0)                                     # 固定随机种子：你造出来的随机模型和文章里一样
# 只读模型的"结构说明书"（多少层、每层多大），参数按训练开始前的方式随机生成，一条资料都没学过
random_model = AutoModelForCausalLM.from_config(AutoConfig.from_pretrained(MODEL)).eval()
n_params = sum(p.numel() for p in trained.parameters())
print(f"两个模型结构完全相同，都有 {n_params / 1e8:.2f} 亿个参数\n")

MODELS = [("随机参数", random_model), ("训练好的", trained)]
STOP = set("，。！？,.!?")


def continue_text(model, prompt, max_tokens=10):
    """每次挑可能性最高的 token 接在后面，写到第一个标点或 max_tokens 个为止。"""
    ids = tokenizer(prompt, return_tensors="pt").input_ids
    out = ""
    for _ in range(max_tokens):
        with torch.no_grad():
            nxt = model(ids).logits[0, -1].argmax().item()
        piece = tokenizer.decode([nxt])
        out += piece
        if piece.strip() and piece.strip()[-1] in STOP:
            break
        ids = torch.cat([ids, torch.tensor([[nxt]])], dim=1)
    return out


# ===== 1. 接一句话 =====
PROMPT = "《三体》是刘慈欣写的"
print(f"=== 1. 接着「{PROMPT}」往下写 ===")
for name, model in MODELS:
    print(f"{name}：{continue_text(model, PROMPT)!r}")

# ===== 2. 一句话就是一组考题：每个位置的正确答案，就是原文里的下一个 token =====
TEXT = "《三体》是刘慈欣写的科幻小说。"
ids = tokenizer(TEXT, return_tensors="pt").input_ids
tokens = [tokenizer.decode([t]) for t in ids[0]]
print(f"\n=== 2. 拿「{TEXT}」当考题：给正确答案的可能性 ===")
probs = {}
for name, model in MODELS:
    with torch.no_grad():
        p = torch.softmax(model(ids).logits[0, :-1], dim=-1)       # 每个位置的可能性表
    probs[name] = [p[i, ids[0, i + 1]].item() for i in range(ids.shape[1] - 1)]
for i in range(ids.shape[1] - 1):
    q = "".join(tokens[: i + 1])
    print(f"{q} → {tokens[i + 1]}    随机参数 {probs['随机参数'][i]:.4%}    训练好的 {probs['训练好的'][i]:.1%}")
for name, model in MODELS:
    with torch.no_grad():
        loss = model(ids, labels=ids).loss.item()          # 交叉熵：每道题的损失取平均
    print(f"{name}模型的平均损失：{loss:.2f}")

# ===== 3. 第一节那张图用的数字 =====
print(f"\n=== 3. 训练好的模型：「{PROMPT}」后面的前 3 名 ===")
ids = tokenizer(PROMPT, return_tensors="pt").input_ids
with torch.no_grad():
    p = torch.softmax(trained(ids).logits[0, -1], dim=-1)
top = torch.topk(p, 3)
print("   ".join(f"{tokenizer.decode([i])} {v:.1%}" for v, i in zip(top.values.tolist(), top.indices.tolist())))
