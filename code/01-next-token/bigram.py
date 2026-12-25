"""01｜预测下一个 token 配套代码（选读）：最笨的"猜下一个字"程序

只看前一个字，靠数次数来猜下一个字，不用任何神经网络。这种模型叫二元模型（bigram）。

运行：python code/01-next-token/bigram.py（只用标准库，不用装任何包）
"""
import random
from collections import Counter, defaultdict

random.seed(0)                                   # 固定随机种子：你跑出来的比例和文章里一样
END = "〔结束〕"
corpus = ["我想看科幻。", "我想看推理。", "我想买书。", "你想看科幻。"]   # 全部的"学习资料"

# ===== 1. 数次数：每个字后面跟过哪些字、各几次 =====
counts = defaultdict(Counter)                    # 学完后 counts["想"] 是 Counter({"看": 3, "买": 1})
for sentence in corpus:
    tokens = list(sentence) + [END]              # 一个字算一个 token，末尾加上〔结束〕
    for prev, nxt in zip(tokens, tokens[1:]):    # 相邻两个字配成一对：(我,想) (想,看) ……
        counts[prev][nxt] += 1

print("=== 1. 数出来的可能性表 ===")
for prev, c in counts.items():
    total = sum(c.values())
    print(f"{prev} → " + "，".join(f"{nxt} {n / total:.0%}" for nxt, n in c.items()))


# ===== 2. 一个字一个字地生成 =====
def generate(start, greedy=False, max_tokens=20):
    text = start
    for _ in range(max_tokens):                  # 最多写 max_tokens 个，防止停不下来
        table = counts[text[-1]]                 # 只看最后一个字，查它的可能性表
        if not table:                            # 这个字从没见过，表是空的，没法往下猜
            break
        if greedy:
            nxt = table.most_common(1)[0][0]     # 挑法一：每次挑第一名
        else:
            nxt = random.choices(list(table), weights=list(table.values()))[0]  # 挑法二：按可能性抽签
        if nxt == END:                           # 挑中〔结束〕就停
            break
        text += nxt                              # 接到后面，下一轮接着猜
    return text


print("\n=== 2. 每次都挑第一名 ===")
print(generate("我", greedy=True))
print(generate("你", greedy=True))

print("\n=== 2. 按可能性抽签：从「你」开始生成 1000 次 ===")
results = Counter(generate("你") for _ in range(1000))
for sentence, n in results.most_common():
    print(f"{sentence}  {n / 1000:.0%}")

print("\n=== 3. 从没见过的字：从「他」开始 ===")
print(generate("他"))
