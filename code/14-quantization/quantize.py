"""14 篇动手：亲手把模型压一压。

  ① 同一个数，用 float32、FP16、BF16 各存一次，看存成了什么
  ② 一组数压成 4 位：正常时什么样，混进一个特别大的数又什么样
  ③ 把 Qwen2.5-1.5B-Instruct 每层的参数表压成 8/4/3/2 位，量困惑度、问两道题

为了看清"存得粗"对回答的影响，程序把数压到档位后又还原回来再算，内存并没有真的变小；
模型大小是按每个数占几位算出来的。
运行：python quantize.py   （16 GB 内存的电脑，CPU 上约 8 分钟）
"""
import json
import math
import os

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

torch.manual_seed(0)
HERE = os.path.dirname(__file__)
NAME = "Qwen/Qwen2.5-1.5B-Instruct"
GROUP = 32                 # 每 32 个数一组，各定各的范围

# ---------- ① 三种存法 ----------
print("【① 同一个数，三种存法】")
for x in [0.0213456, 70000.0]:
    row = [f"{t}: {torch.tensor(x, dtype=d).item():.7g}"
           for t, d in [("float32", torch.float32), ("FP16", torch.float16), ("BF16", torch.bfloat16)]]
    print(f"{x:<10g} →  " + "　".join(row))


# ---------- ② 一组数压成 4 位 ----------
def quantize(w, bits, group=GROUP):
    """对称量化：每组按最大的绝对值定"每一档代表多少"，每个数挑最近的一档，再还原成近似值。"""
    top = 2 ** (bits - 1) - 1                                  # 4 位：−7 到 7，共 15 档
    g = w.reshape(-1, group)                                   # 每 group 个数一组
    step = g.abs().amax(dim=1, keepdim=True) / top             # 看这组数的范围，定每一档代表多少
    levels = (g / step).round().clamp(-top, top)               # 每个数挑最近的一档
    return (levels * step).reshape(w.shape), levels.reshape(w.shape), step


print("\n【② 一组数压成 4 位】")
for nums in [[0.12, -0.31, 0.05, 0.20, -0.08, 0.27], [0.12, -0.31, 0.05, 0.20, -0.08, 3.0]]:
    w = torch.tensor(nums)
    back, levels, step = quantize(w, 4, group=len(nums))
    print(f"原来的数：{nums}")
    print(f"  每一档代表 {step.item():.3f}，存成第几档：{[int(v) for v in levels]}")
    print(f"  还原回来：{[round(v, 3) for v in back.tolist()]}")

# ---------- ③ 真实模型压成不同位数 ----------
tok = AutoTokenizer.from_pretrained(NAME)
books = json.load(open(os.path.join(HERE, "..", "data", "books.json"), encoding="utf-8"))
TEXT = "\n".join(f"《{b['title']}》，{b['author']}著。{b['intro']}" for b in books)   # 量困惑度用的文字
QUESTIONS = ["《白夜行》的作者是谁？只回答名字。",
             "把“欢迎光临”翻译成英文。只回答译文。",
             "用一句话介绍《小王子》。"]


def load():
    return AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32).eval()


def perplexity(model):
    """困惑度：模型猜下一个 token 时，平均在几个候选之间犹豫。等于平均损失取指数，越低越好。"""
    ids = tok(TEXT, return_tensors="pt")["input_ids"]
    with torch.no_grad():
        loss = model(ids, labels=ids).loss
    return math.exp(loss.item())


def answer(model, q):
    ids = tok.apply_chat_template([{"role": "user", "content": q}], add_generation_prompt=True,
                                  return_tensors="pt", return_dict=True)
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=60, do_sample=False, repetition_penalty=1.0)
    text = tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)
    text = " ".join(text.split())
    return text if len(text) <= 60 else text[:60] + "……"


print(f"\n【③ 把 {NAME} 压成不同位数】（量困惑度用的文字：书店 12 本书的简介，{len(tok(TEXT)['input_ids'])} 个 token）")
model = load()
linears = [m for layer in model.model.layers for m in layer.modules() if isinstance(m, torch.nn.Linear)]
n_linear = sum(m.weight.numel() for m in linears)
n_other = sum(p.numel() for p in model.parameters()) - n_linear     # embedding 表等，保持 16 位不压


def size_gb(bits, group=GROUP):
    per = bits + (16 / group if bits < 16 else 0)                    # 每组还要多存一个 16 位的"每一档代表多少"
    return (n_linear * per + n_other * 16) / 8 / 1e9


configs = [("原版（16 位）", None, None), ("8 位", 8, GROUP), ("4 位", 4, GROUP),
           ("4 位，不分组", 4, None), ("3 位", 3, GROUP), ("2 位", 2, GROUP)]
for label, bits, group in configs:
    if bits:
        del model                                                     # 先放掉上一份，内存里只留一个模型
        model = load()
        with torch.no_grad():
            for layer in model.model.layers:
                for m in layer.modules():
                    if isinstance(m, torch.nn.Linear):
                        w = m.weight.data
                        m.weight.data = quantize(w, bits, group or w.shape[1])[0]   # 不分组：一整行共用一个范围
    size = size_gb(16) if not bits else size_gb(bits, group or 1536)
    print(f"\n=== {label}　约 {size:.2f} GB　困惑度 {perplexity(model):.2f} ===")
    for q in QUESTIONS:
        print(f"  {q.split('？')[0].split('。')[0]} → {answer(model, q)}")
