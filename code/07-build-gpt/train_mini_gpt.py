"""07｜把零件拼成一个 GPT 配套代码（选读）：从零拼一个迷你 GPT，用宋词训练它

结构和 Qwen2.5-0.5B 一样（归一化 → 注意力 → 加回原稿；归一化 → 前馈网络 → 加回原稿），只是每个零件都缩小了。
为了代码短，有两处简化：位置信息用第 06 篇讲的"位置表"，没用 RoPE；前馈网络用最基本的写法，没有 Qwen 那道额外的开关。
一个字算一个 token（没用第 02 篇的 BPE），也是为了代码短。

安装：uv pip install torch
运行：python code/07-build-gpt/train_mini_gpt.py
（第一次运行会从 GitHub 下载约 2MB 的宋词，来自开源项目 chinese-poetry）
"""
import json
import math
import os
import time
import urllib.parse
import urllib.request

import torch
import torch.nn as nn
import torch.nn.functional as F

torch.manual_seed(0)

# ===== 训练资料：约 5000 首宋词 =====
HERE = os.path.dirname(os.path.abspath(__file__))
ci = []
for name in [f"ci.song.{n}.json" for n in (0, 1000, 2000, 3000, 4000)]:
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        print(f"下载 {name}……")
        url = "https://raw.githubusercontent.com/chinese-poetry/chinese-poetry/master/" + urllib.parse.quote(f"宋词/{name}")
        urllib.request.urlretrieve(url, path)
    ci += json.load(open(path, encoding="utf-8"))

text = "\n".join("".join(c["paragraphs"]) for c in ci)
chars = sorted(set(text))                        # 词表：出现过的所有字
stoi = {c: i for i, c in enumerate(chars)}
encode = lambda s: [stoi[c] for c in s]
decode = lambda ids: "".join(chars[i] for i in ids)

data = torch.tensor(encode(text))
split = int(len(data) * 0.9)
train_data, val_data = data[:split], data[split:]   # 留 10% 不参加训练，用来检查是学到了规律还是死记硬背

VOCAB = len(chars)
D, HEADS, LAYERS, CTX = 128, 4, 4, 64            # 每个 token 128 个数，每层 4 个头，叠 4 层，一次最多读 64 个字
BATCH, STEPS, LR = 32, 3000, 1e-3
device = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"


# ===== 模型：前几篇讲的零件，拼在一起 =====
class Attention(nn.Module):                      # 第 05、06 篇：多头注意力
    def __init__(self):
        super().__init__()
        self.qkv = nn.Linear(D, 3 * D, bias=False)   # Q、K、V 三张参数表，合在一起存
        self.out = nn.Linear(D, D, bias=False)       # 各个头的结果拼起来之后，再乘一张表整理
        self.register_buffer("mask", torch.tril(torch.ones(CTX, CTX)).bool())

    def forward(self, x):
        B, T, _ = x.shape
        q, k, v = self.qkv(x).split(D, dim=-1)
        q, k, v = [t.view(B, T, HEADS, D // HEADS).transpose(1, 2) for t in (q, k, v)]   # 切给每个头
        scores = q @ k.transpose(-2, -1) / math.sqrt(D // HEADS)          # 打分
        scores = scores.masked_fill(~self.mask[:T, :T], float("-inf"))    # 因果遮罩：只能往前看
        y = scores.softmax(-1) @ v                                        # 换成百分比，按比例混合 V
        return self.out(y.transpose(1, 2).reshape(B, T, D))


class FFN(nn.Module):                            # 本篇：前馈网络
    def __init__(self):
        super().__init__()
        self.up = nn.Linear(D, 4 * D)            # 第一张表：展开成 4 倍
        self.down = nn.Linear(4 * D, D)          # 第二张表：收回原来的长度

    def forward(self, x):
        return self.down(F.silu(self.up(x)))     # 中间那道"开关"：激活函数 SiLU


class Block(nn.Module):                          # 一层
    def __init__(self):
        super().__init__()
        self.norm1, self.attn = nn.RMSNorm(D), Attention()
        self.norm2, self.ffn = nn.RMSNorm(D), FFN()

    def forward(self, x):
        x = x + self.attn(self.norm1(x))         # 归一化 → 注意力 → 加回原来的向量（残差）
        x = x + self.ffn(self.norm2(x))          # 归一化 → 前馈网络 → 加回原来的向量
        return x


class GPT(nn.Module):
    def __init__(self):
        super().__init__()
        self.tok = nn.Embedding(VOCAB, D)        # 第 03 篇：embedding 表
        self.pos = nn.Embedding(CTX, D)          # 第 06 篇：位置表
        self.blocks = nn.Sequential(*[Block() for _ in range(LAYERS)])
        self.norm = nn.RMSNorm(D)

    def forward(self, idx):
        x = self.tok(idx) + self.pos(torch.arange(idx.shape[1], device=idx.device))
        x = self.norm(self.blocks(x))
        return x @ self.tok.weight.T             # 输出层：和 embedding 表每一行做点积（权重共享）


model = GPT().to(device)
for m in model.modules():                        # 参数一开始填很小的随机数
    if isinstance(m, (nn.Linear, nn.Embedding)):
        nn.init.normal_(m.weight, std=0.02)
        if getattr(m, "bias", None) is not None:
            nn.init.zeros_(m.bias)

n_params = sum(p.numel() for p in model.parameters())
print(f"训练资料 {len(text):,} 个字，词表 {VOCAB} 个字，模型 {n_params:,} 个参数")


# ===== 训练：第 04 篇的四步 =====
def batch(src):
    i = torch.randint(len(src) - CTX - 1, (BATCH,))
    x = torch.stack([src[j:j + CTX] for j in i])
    y = torch.stack([src[j + 1:j + CTX + 1] for j in i])     # 正确答案：每个位置的下一个字
    return x.to(device), y.to(device)


def loss_of(x, y):
    return F.cross_entropy(model(x).view(-1, VOCAB), y.view(-1))


@torch.no_grad()
def val_loss():
    return sum(loss_of(*batch(val_data)).item() for _ in range(20)) / 20


@torch.no_grad()
def write(start="春", n=40):
    idx = torch.tensor([encode(start)], device=device)
    for _ in range(n):
        logits = model(idx[:, -CTX:])[:, -1]                  # 只用最后一个位置的分数
        idx = torch.cat([idx, torch.multinomial((logits / 0.8).softmax(-1), 1)], dim=1)   # 抽签，接到后面
    return decode(idx[0].tolist()).replace("\n", " / ")


optimizer = torch.optim.AdamW(model.parameters(), lr=LR)
print(f"\n训练前    验证损失 {val_loss():.2f}（在 {VOCAB} 个字里瞎猜是 {math.log(VOCAB):.2f}）")
print(f"          {write()}")

start = time.time()
for step in range(1, STEPS + 1):
    loss = loss_of(*batch(train_data))           # 做题 + 判卷
    optimizer.zero_grad()
    loss.backward()                              # 追责（反向传播）
    optimizer.step()                             # 修改
    if step % 500 == 0:
        print(f"\n第 {step} 步  训练损失 {loss.item():.2f}  验证损失 {val_loss():.2f}")
        print(f"          {write()}")
print(f"\n训练 {STEPS} 步，用时 {time.time() - start:.0f} 秒")
