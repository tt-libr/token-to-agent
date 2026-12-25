"""11｜DPO 配套代码（选读）：用真实模型练一次 DPO

模型：Qwen2.5-0.5B-Instruct。顾客问"有没有像《三体》这样的科幻小说？"，让它自己抽签写 64 次，
最常见的回答是"有，比如《三体》系列。"（推荐的就是顾客提到的那本，等于没答），
偶尔会写出"有，比如刘慈欣的《流浪地球》系列。"。店长选后者，于是得到一条 DPO 数据：
  A（选中的）= 有，比如刘慈欣的《流浪地球》系列。
  B（没选的）= 有，比如《三体》系列。
两个回答都是模型自己写出来的。

  0. 让模型对这个问题抽签写 64 次，看它平时怎么答
  1. 训练前：参考模型写出 A、B 的可能性，以及两个回答分叉那一步的可能性
  2. 拿这一条数据反复练 8 步，每步打印 A、B 的倍数、分差、损失
  3. 练 1 步和练 8 步之后，模型对这个问题怎么答；换一个没练过的问题怎么答
  4. 对照：换成一个人写的、模型自己几乎不会这样写的 A，可能性有多大

安装：uv pip install torch transformers
运行：python code/11-dpo/dpo_real.py
（需要约 8 GB 内存；CPU 上跑完约 3 分钟）
"""
from collections import Counter

import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
SYSTEM = {"role": "system", "content": "你是街角书店的店员，回答要简短。"}
QUESTION = "有没有像《三体》这样的科幻小说？"
BETA = 0.1        # 绳子的松紧，DPO 常用 0.1
STEPS = 8

prompt_ids = tokenizer.apply_chat_template([SYSTEM, {"role": "user", "content": QUESTION}],
                                           add_generation_prompt=True, return_tensors="pt",
                                           return_dict=True)["input_ids"][0]


def encode(answer):
    return torch.tensor(tokenizer(answer + "<|im_end|>").input_ids)   # 回答末尾的结束符也算进去


A = encode("有，比如刘慈欣的《流浪地球》系列。")
B = encode("有，比如《三体》系列。")
HUMAN = encode("有。推荐《球状闪电》，也是刘慈欣写的，同样从一个奇特的物理现象讲起。")


def token_logprobs(answer_ids):
    """把"问题 + 回答"整段喂进去，查出回答里每个 token 的 ln(可能性)。回答是现成的，不抽签"""
    ids = torch.cat([prompt_ids, answer_ids]).unsqueeze(0)
    logits = model(ids).logits[0]
    tables = F.log_softmax(logits[len(prompt_ids) - 1:-1], dim=-1)   # 每个位置猜的是下一个 token
    return tables.gather(1, answer_ids.unsqueeze(1)).squeeze(1)


def answer(question, max_new=40):
    ids = tokenizer.apply_chat_template([SYSTEM, {"role": "user", "content": question}],
                                        add_generation_prompt=True, return_tensors="pt", return_dict=True)
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=max_new, do_sample=False)
    return tokenizer.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)


# ===== 0. 抽签写 64 次 =====
print("=== 0. 抽签写 64 次，最常见的几种回答 ===")
torch.manual_seed(1)
inputs = tokenizer.apply_chat_template([SYSTEM, {"role": "user", "content": QUESTION}],
                                       add_generation_prompt=True, return_tensors="pt", return_dict=True)
counts = Counter()
for _ in range(4):                                                # 每批 16 个，一共 64 个
    with torch.no_grad():
        out = model.generate(inputs["input_ids"].repeat(16, 1), attention_mask=inputs["attention_mask"].repeat(16, 1),
                             max_new_tokens=60, do_sample=True, temperature=1.0)
    counts.update(tokenizer.decode(o[inputs["input_ids"].shape[1]:], skip_special_tokens=True) for o in out)
for text, n in counts.most_common(3):
    print(f"{n:>2} 次  {text}")
a_text = tokenizer.decode(A[:-1])
print(f"{counts[a_text]:>2} 次  {a_text}\n")


# ===== 1. 训练前 =====
# 参考模型就是训练前的这份模型。它的数每条数据算一次就够，提前算好存起来，训练时不用再开一份
print("=== 1. 训练前（参考模型）===")
with torch.no_grad():
    ref_A, ref_B, ref_H = token_logprobs(A), token_logprobs(B), token_logprobs(HUMAN)
print(f"写出 A 的可能性：{ref_A.sum().exp().item():.2e}")
print(f"写出 B 的可能性：{ref_B.sum().exp().item():.2e}")
split = next(i for i in range(len(B)) if A[i] != B[i])           # 两个回答从第几个 token 开始不一样
same = tokenizer.decode(A[:split])
print(f"两个回答前面的「{same}」一样，从下一个 token 分叉：")
print(f"  A 写「{tokenizer.decode(A[split:split + 1])}」的可能性 {ref_A[split].exp().item():.1%}")
print(f"  B 写「{tokenizer.decode(B[split:split + 1])}」的可能性 {ref_B[split].exp().item():.1%}")
print(f"训练前它的回答：{answer(QUESTION)}\n")


# ===== 2. 训练 =====
print("=== 2. 拿这一条数据反复练 ===")
print("步   A 的倍数   B 的倍数     分差   认为 A 更好   损失")
optimizer = torch.optim.Adam(model.parameters(), lr=5e-7)
for step in range(STEPS + 1):
    pol_A, pol_B = token_logprobs(A), token_logprobs(B)          # 训练中的模型
    score_A = BETA * (pol_A.sum() - ref_A.sum())                 # A 的分 = β × ln(倍数)
    score_B = BETA * (pol_B.sum() - ref_B.sum())
    diff = score_A - score_B
    loss = -F.logsigmoid(diff)                                    # 和训练奖励模型一样：分差 → sigmoid → 损失
    ratio_A = (pol_A.sum() - ref_A.sum()).exp().item()
    ratio_B = (pol_B.sum() - ref_B.sum()).exp().item()
    print(f"{step:>2}   {ratio_A:8.3g}   {ratio_B:8.3g}   {diff.item():6.2f}   {torch.sigmoid(diff).item():9.1%}   {loss.item():.3f}")
    if step == STEPS:
        break
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    if step + 1 == 1:
        after_1 = (answer(QUESTION), answer("有没有像《白夜行》这样的推理小说？"))


# ===== 3. 练完以后怎么答 =====
print("\n=== 3. 练完以后怎么答 ===")
print(f"练 1 步后：{after_1[0]}")
print(f"练 {STEPS} 步后：{answer(QUESTION)}")
print(f"没练过的问题「有没有像《白夜行》这样的推理小说？」，练 1 步后：{after_1[1]}")


# ===== 4. 对照：人写的 A =====
print("\n=== 4. 对照：人写的回答 ===")
print(f"参考模型写出人写的那句「{tokenizer.decode(HUMAN[:-1])}」的可能性：{ref_H.sum().exp().item():.2e}")
