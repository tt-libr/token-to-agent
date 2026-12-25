"""07｜把零件拼成一个 GPT 配套代码（选读）：把 Qwen2.5-0.5B 拆开看

用开源模型 Qwen2.5-0.5B（基座版）和 04 篇那句"《三体》是刘慈欣写的"：
  1. 一句话从进去到出来，每一步的形状
  2. 一层里有什么
  3. 参数都在哪：embedding、注意力、前馈网络各占多少
  4. 最后一步：拿最后一个位置的向量，和 embedding 表里每一行比，自己算出可能性表，和模型的输出对一对

安装：uv pip install torch transformers
运行：python code/07-build-gpt/anatomy.py
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-0.5B"
tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).eval()
cfg = model.config

TEXT = "《三体》是刘慈欣写的"
ids = tokenizer(TEXT, return_tensors="pt").input_ids
tokens = [tokenizer.decode([t]) for t in ids[0]]

# ===== 1. 一路上的形状 =====
print(f"=== 1. 「{TEXT}」从进去到出来 ===")
print(f"切成 {len(tokens)} 个 token：{' / '.join(tokens)}")
with torch.no_grad():
    out = model(ids, output_hidden_states=True)
h = out.hidden_states
print(f"查完 embedding 表：{tuple(h[0].shape[1:])}（每个 token 一串 {cfg.hidden_size} 个数）")
print(f"经过第 1 层：{tuple(h[1].shape[1:])}，经过第 {cfg.num_hidden_layers} 层：{tuple(h[-1].shape[1:])}（形状一直不变）")
print(f"取最后一个位置：{tuple(h[-1][0, -1].shape)}")
print(f"和词表里每个 token 比一比：{tuple(out.logits[0, -1].shape)} 个分数")

# ===== 2. 一层里有什么 =====
print("\n=== 2. 第 1 层里有什么（24 层结构完全一样，只是参数不同）===")
print(model.model.layers[0])

# ===== 3. 参数都在哪 =====
groups = {"embedding 表": 0, "注意力": 0, "前馈网络": 0, "归一化": 0}
for name, p in model.named_parameters():
    if "embed_tokens" in name:
        groups["embedding 表"] += p.numel()
    elif "self_attn" in name:
        groups["注意力"] += p.numel()
    elif "mlp" in name:
        groups["前馈网络"] += p.numel()
    else:
        groups["归一化"] += p.numel()
total = sum(groups.values())
print(f"\n=== 3. 参数都在哪（一共 {total / 1e8:.2f} 亿）===")
for k, v in groups.items():
    print(f"{k}：{v / 1e8:.4f} 亿，占 {v / total:.1%}")
same = model.lm_head.weight.data_ptr() == model.model.embed_tokens.weight.data_ptr()
print(f"输出时用的表和 embedding 表是同一张吗？{same}")

# ===== 4. 最后一步：自己算一遍可能性表 =====
print("\n=== 4. 最后一步：和 embedding 表里每一行做点积 ===")
with torch.no_grad():
    # 最后一个位置的向量。transformers 返回的最后一项，已经做过 24 层之后的那一次归一化，直接拿来用
    last = out.hidden_states[-1][0, -1]
    scores = model.model.embed_tokens.weight @ last           # 和 151936 行逐一做点积，每行得一个分
    probs = torch.softmax(scores, dim=-1)                     # 分数换成可能性
top = torch.topk(probs, 3)
print("自己算：" + "   ".join(f"{tokenizer.decode([i])} {p:.1%}" for p, i in zip(top.values.tolist(), top.indices.tolist())))
top = torch.topk(torch.softmax(out.logits[0, -1], dim=-1), 3)
print("模型给：" + "   ".join(f"{tokenizer.decode([i])} {p:.1%}" for p, i in zip(top.values.tolist(), top.indices.tolist())))

# ===== 5. 关掉一部分零件，看还能不能答对 =====
# 用"钩子"把第 7–18 层里注意力或前馈网络的输出改成全 0：这一步什么都没算出来，原稿原样往下传（残差）
def predict(text, part=None, layers=range(6, 18)):
    hooks = []
    if part:
        for i in layers:
            module = getattr(model.model.layers[i], part)
            zero = (lambda m, inp, out: (torch.zeros_like(out[0]),) + tuple(out[1:])) if part == "self_attn" \
                else (lambda m, inp, out: torch.zeros_like(out))
            hooks.append(module.register_forward_hook(zero))
    x = tokenizer(text, return_tensors="pt").input_ids
    with torch.no_grad():
        p = torch.softmax(model(x).logits[0, -1], dim=-1)
    for hk in hooks:
        hk.remove()
    top = torch.topk(p, 3)
    return "   ".join(f"{tokenizer.decode([i])!r} {v:.1%}" for v, i in zip(top.values.tolist(), top.indices.tolist()))


PROMPT = "《三体》的作者是刘慈"
print(f"\n=== 5. 「{PROMPT}」后面接什么：关掉第 7–18 层的一部分零件 ===")
print(f"完整的模型：      {predict(PROMPT)}")
print(f"关掉前馈网络：    {predict(PROMPT, 'mlp')}")
print(f"关掉注意力：      {predict(PROMPT, 'self_attn')}")
