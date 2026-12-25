"""13 篇动手第 2 步：手写 LoRA，用合成的书店对话给 Qwen2.5-1.5B-Instruct 做一次 SFT。

  ① 训练前，先问几个训练数据里没有的问题
  ② 把每层注意力的 q_proj、v_proj 换成带 LoRA 的版本，原参数全部冻住
  ③ 用 bookstore_sft.json 训练，只算回答部分的损失（和 09 篇一样）
  ④ 再问同样的问题；然后把 LoRA 合并回原参数，确认回答一字不差
运行：python lora_sft.py   （16 GB 内存的电脑，CPU 上约 25 分钟）
想快一点，可以换小模型：MODEL=Qwen/Qwen2.5-0.5B-Instruct python lora_sft.py
"""
import json
import os
import random
import tempfile
import time

import torch
import torch.nn as nn
from transformers import AutoModelForCausalLM, AutoTokenizer

torch.manual_seed(0)
random.seed(0)
HERE = os.path.dirname(__file__)
NAME = os.environ.get("MODEL", "Qwen/Qwen2.5-1.5B-Instruct")
R, ALPHA = 8, 16           # 秩 r，和缩放系数 alpha：LoRA 算出来的修改量要乘上 alpha / r
LR, EPOCHS = float(os.environ.get("LR", "2e-4")), int(os.environ.get("EPOCHS", "3"))
TESTS = ["有没有像《三体》这样的科幻小说？",
         "有没有像《白夜行》这样的推理小说？",
         "想给 8 岁的女儿挑本书，她喜欢小动物。",
         "最近工作压力大，想找本轻松点的书。",
         "Python 里怎么打印 hello world？"]


class LoRALinear(nn.Module):
    def __init__(self, base, r=R, alpha=ALPHA):
        super().__init__()
        self.base = base                                                  # 原来的参数表，冻住不改
        self.A = nn.Parameter(torch.randn(r, base.in_features) * 0.01)   # 一边是随机小数
        self.B = nn.Parameter(torch.zeros(base.out_features, r))          # 一边全是 0：开局修改量是 0
        self.scale = alpha / r

    def forward(self, x):
        return self.base(x) + (x @ self.A.T @ self.B.T) * self.scale    # 原表算出来的 + LoRA 算出来的

    def merged(self):
        self.base.weight.data += (self.B @ self.A) * self.scale          # 合并：把修改量写进原表
        return self.base


tok = AutoTokenizer.from_pretrained(NAME)
model = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32)
n_base = sum(p.numel() for p in model.parameters())


def ask(q):
    ids = tok.apply_chat_template([{"role": "user", "content": q}], add_generation_prompt=True, return_tensors="pt", return_dict=True)
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=120, do_sample=False)
    return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()


# ---------- ① 训练前 ----------
model.eval()
before = [ask(q) for q in TESTS]

# ---------- ② 换上 LoRA，原参数冻住 ----------
for p in model.parameters():
    p.requires_grad = False
for layer in model.model.layers:
    layer.self_attn.q_proj = LoRALinear(layer.self_attn.q_proj)
    layer.self_attn.v_proj = LoRALinear(layer.self_attn.v_proj)
lora = [p for n, p in model.named_parameters() if n.endswith(".A") or n.endswith(".B")]
n_lora = sum(p.numel() for p in lora)
print(f"原模型参数 {n_base:,} 个，全部冻住；LoRA 要练的参数 {n_lora:,} 个，占 {n_lora / n_base:.2%}")

# ---------- ③ 训练：只算回答部分的损失 ----------
data = json.load(open(os.path.join(HERE, "bookstore_sft.json"), encoding="utf-8"))
examples = []
for d in data:
    prompt = tok.apply_chat_template([{"role": "user", "content": d["question"]}], tokenize=False, add_generation_prompt=True)
    p_ids = tok(prompt)["input_ids"]
    a_ids = tok(d["answer"] + "<|im_end|>")["input_ids"]
    ids = torch.tensor([p_ids + a_ids])
    labels = torch.tensor([[-100] * len(p_ids) + a_ids])                 # 问题部分不算损失
    examples.append((ids, labels))
print(f"训练数据 {len(examples)} 条，练 {EPOCHS} 轮，学习率 {LR:g}")

optimizer = torch.optim.Adam(lora, lr=LR)
model.train()
t0 = time.time()
for epoch in range(EPOCHS):
    random.shuffle(examples)
    total = 0.0
    for ids, labels in examples:
        loss = model(input_ids=ids, labels=labels).loss
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()
        total += loss.item()
    print(f"第 {epoch + 1} 轮　平均损失 {total / len(examples):.2f}")
print(f"训练用时 {time.time() - t0:.0f} 秒")

# ---------- ④ 训练后 ----------
model.eval()
after = [ask(q) for q in TESTS]
for q, b, a in zip(TESTS, before, after):
    print(f"\n问：{q}\n训练前：{b}\n训练后：{a}")

# LoRA 单独存成文件有多大
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "lora.pt")
    torch.save({n: p.detach() for n, p in model.named_parameters() if n.endswith(".A") or n.endswith(".B")}, path)
    lora_mb = os.path.getsize(path) / 1e6
print(f"\nLoRA 单独存成文件：{lora_mb:.1f} MB；原模型按同样精度（每个参数 4 字节）：{n_base * 4 / 1e6:.0f} MB")

# 合并：把修改量写进原表，再换回普通的线性层
for layer in model.model.layers:
    layer.self_attn.q_proj = layer.self_attn.q_proj.merged()
    layer.self_attn.v_proj = layer.self_attn.v_proj.merged()
merged = [ask(q) for q in TESTS]
print(f"合并后参数 {sum(p.numel() for p in model.parameters()):,} 个；回答和合并前一字不差：{merged == after}")
