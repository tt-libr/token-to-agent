"""12 篇动手 2：用真实模型走一步 GRPO。

流程和 DeepSeek-R1 训练时一样，只是规模缩到笔记本能跑：
  ① 同一道算账题，让模型抽签写 8 个回答
  ② 判分程序只看最后一行"答案：数字"对不对，对 1 分，错 0 分
  ③ 组内算优势：(得分 − 组平均) ÷ 组标准差
  ④ 用 GRPO 的损失（带裁剪和 KL）改一步参数
  ⑤ 再读一遍这 8 个回答，看每个回答的可能性变成了原来的几倍

为了让 16 GB 内存的电脑跑得动，只改最后两层的参数，其余冻住（全部一起改要 20 多 GB）。
运行：python grpo_step.py   （CPU 上约 5 分钟）
"""
import os
import re

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

torch.manual_seed(0)
NAME = "Qwen/Qwen2.5-1.5B-Instruct"
G = 8                      # 一组写几个回答
CLIP = 0.2                 # 裁剪：每个 token 的可能性一步只许变到 0.8～1.2 倍
BETA = 0.04                # KL 惩罚的力度，DeepSeekMath 论文用的就是 0.04
LR = float(os.environ.get("LR", "1e-6"))
QUESTION = "《三体》23 元一本。买 3 本《三体》，再买 1 本 32 元的《球状闪电》，一共多少元？\n请一步步算，最后一行只写：答案：数字"
ANSWER = 101

tok = AutoTokenizer.from_pretrained(NAME)
model = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32)

# 只训练最后两层和最后的归一化层
for p in model.parameters():
    p.requires_grad = False
trainable = [p for m in [*model.model.layers[-2:], model.model.norm] for p in m.parameters()]
for p in trainable:
    p.requires_grad = True
optimizer = torch.optim.Adam(trainable, lr=LR)


def reward(text):
    """判分程序：最后一行要写成"答案：数字"，数字等于标准答案才给 1 分。算对了但没按格式写，也是 0 分。"""
    lines = [ln.strip() for ln in text.strip().split("\n") if ln.strip()]
    m = re.search(r"答案[：:]\s*([\d.]+)", lines[-1]) if lines else None
    return 1.0 if m and float(m.group(1).rstrip(".")) == ANSWER else 0.0


def advantages(scores):
    """GRPO 的优势：和组内平均比，再除以组内标准差。全对或全错时标准差是 0，优势全是 0。"""
    s = torch.tensor(scores)
    std = s.std(unbiased=False)
    return (s - s.mean()) / std if std > 0 else torch.zeros_like(s)


# ---------- ① 抽签写 8 个回答 ----------
prompt = tok.apply_chat_template([{"role": "user", "content": QUESTION}], tokenize=False, add_generation_prompt=True)
enc = tok([prompt] * G, return_tensors="pt")
P = enc["input_ids"].shape[1]
model.eval()
with torch.no_grad():
    out = model.generate(**enc, max_new_tokens=256, do_sample=True)   # 用模型自带的抽签设置
gen = out[:, P:]
# 每个回答到第一个结束符为止，后面的填充不算
is_end = (gen == tok.convert_tokens_to_ids("<|im_end|>")) | (gen == tok.pad_token_id)
first_end = torch.where(is_end.any(1), is_end.float().argmax(1), torch.full((G,), gen.shape[1]))
mask = torch.arange(gen.shape[1])[None, :] <= first_end[:, None]
texts = [tok.decode(gen[i, : first_end[i]], skip_special_tokens=True) for i in range(G)]


def token_logps(i):
    """第 i 个回答里，每个实际写出的 token 的对数可能性。"""
    n = int(mask[i].sum())
    ids = out[i : i + 1, : P + n]
    logits = model(ids).logits[0, P - 1 : P + n - 1]
    return torch.log_softmax(logits.float(), -1).gather(-1, ids[0, P:, None]).squeeze(-1)


# ---------- ② 判分，③ 算优势 ----------
scores = [reward(t) for t in texts]
adv = advantages(scores)
print(f"题目：{QUESTION.splitlines()[0]}（标准答案 {ANSWER}）\n")
for i, t in enumerate(texts):
    last = [ln for ln in t.strip().split("\n") if ln.strip()][-1].strip()
    print(f"回答 {i + 1}　长 {int(mask[i].sum()):3d} 个 token　最后一行：{last[:30]}")
s = torch.tensor(scores)
print(f"\n得分：{[int(x) for x in scores]}")
print(f"组平均 {s.mean():.3f}，组标准差 {s.std(unbiased=False):.3f}")
print(f"优势：{[round(float(a), 2) for a in adv]}")
print(f"（对照：如果 8 个全对，优势是 {[round(float(a), 2) for a in advantages([1.0] * G)]}）")

# ---------- ④ 用 GRPO 的损失改一步 ----------
with torch.no_grad():
    old = [token_logps(i) for i in range(G)]      # 改之前的可能性；第一步时它也就是参考模型
ref = old
model.train()
optimizer.zero_grad()
for i in range(G):
    logp = token_logps(i)
    ratio = torch.exp(logp - old[i])                                  # 现在 ÷ 改之前，第一步时全是 1
    surrogate = torch.min(ratio * adv[i], ratio.clamp(1 - CLIP, 1 + CLIP) * adv[i])
    kl = torch.exp(ref[i] - logp) - (ref[i] - logp) - 1               # 离参考模型多远，第一步时是 0
    loss = -(surrogate - BETA * kl).mean() / G                        # 每个回答内部按 token 平均
    loss.backward()
optimizer.step()

# ---------- ⑤ 再读一遍，看可能性变了几倍 ----------
model.eval()
print(f"\n改一步（Adam，学习率 {LR:g}，只改最后两层）之后，每个回答被写出来的可能性：")
with torch.no_grad():
    for i in range(G):
        times = torch.exp(token_logps(i).sum() - old[i].sum())
        print(f"回答 {i + 1}　得分 {int(scores[i])}　优势 {float(adv[i]):+.2f}　→ 变成原来的 {float(times):.3g} 倍")

print("\n--- 回答 1 全文 ---\n" + texts[0])
for i in range(G):
    if scores[i] == 0:
        print(f"\n--- 回答 {i + 1} 全文（0 分）---\n" + texts[i])
