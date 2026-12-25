"""05｜注意力 配套代码（选读）：在真实模型里看"这样的"在看谁

用开源模型 Qwen2.5-0.5B-Instruct，对比两句话：
  有没有像《三体》这样的科幻小说？
  有没有像《活着》这样的小说？
  1. 第 15 层第 14 个头里，"这样的"把注意力分给了哪些 token
  2. 同一个头里，第一句话每个 token 的注意力（画因果遮罩那张图用）

安装：uv pip install torch transformers
运行：python code/05-attention/attention_real.py
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
LAYER, HEAD = 14, 13            # 从 0 开始数：第 15 层的第 14 个头

tokenizer = AutoTokenizer.from_pretrained(MODEL)
# eager：用最直白的方式算注意力，才能把每一组注意力百分比取出来看（默认的加速实现不返回它们）
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32, attn_implementation="eager").eval()
cfg = model.config
print(f"这个模型有 {cfg.num_hidden_layers} 层，每层 {cfg.num_attention_heads} 个头，"
      f"一共 {cfg.num_hidden_layers * cfg.num_attention_heads} 组注意力\n")

SENTENCES = ["有没有像《三体》这样的科幻小说？", "有没有像《活着》这样的小说？"]
runs = []
for text in SENTENCES:
    ids = tokenizer(text, return_tensors="pt").input_ids
    with torch.no_grad():
        out = model(ids, output_attentions=True)
    tokens = [tokenizer.decode([t]) for t in ids[0]]
    runs.append((tokens, out, tokens.index("这样的")))

# ===== 1. 第 15 层第 14 个头：「这样的」在看谁 =====
print(f"=== 1. 第 {LAYER + 1} 层第 {HEAD + 1} 个头：「这样的」把注意力分给了谁 ===")
for tokens, out, q in runs:
    row = out.attentions[LAYER][0, HEAD, q, : q + 1]          # 只能看自己和前面的 token
    print("".join(tokens))
    print("   " + "   ".join(f"{tok} {p:.0%}" for tok, p in zip(tokens, row.tolist())))

# ===== 2. 同一个头，第一句话里每个 token 的注意力 =====
tokens, out, _ = runs[0]
att = out.attentions[LAYER][0, HEAD]
print(f"\n=== 2. 同一个头，第一句话里每个 token 看前面各个 token 的百分比（- 表示看不到）===")
for i, tok in enumerate(tokens):
    cells = [f"{att[i, j].item():4.0%}" if j <= i else "   -" for j in range(len(tokens))]
    print(f"{tok:<4}" + " ".join(cells))
