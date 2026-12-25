"""02｜分词与 BPE 配套代码（选读）：手写一个 BPE

资料里只有 4 个词：科幻小说 ×10、推理小说 ×6、小说集 ×4、科幻片 ×5。
从单个字开始，合并 3 轮，再用学到的规则去切几个资料里没出现过的词。

运行：python code/02-bpe/bpe.py（只用标准库，不用装任何包）
"""
from collections import Counter

corpus = {"科幻小说": 10, "推理小说": 6, "小说集": 4, "科幻片": 5}


def count_pairs(splits):
    """把每个词当前的切法过一遍，相邻两块算一对，乘上这个词的出现次数。"""
    pairs = Counter()
    for word, tokens in splits.items():
        for a, b in zip(tokens, tokens[1:]):
            pairs[(a, b)] += corpus[word]
    return pairs


def merge(tokens, a, b):
    """在一个词里，把所有"a 紧跟着 b"粘成一块。"""
    out, i = [], 0
    while i < len(tokens):
        if i < len(tokens) - 1 and tokens[i] == a and tokens[i + 1] == b:
            out.append(a + b)
            i += 2
        else:
            out.append(tokens[i])
            i += 1
    return out


def show(tokens):
    return "".join(f"[{t}]" for t in tokens)


# ===== 编字典：反复"数 → 挑最多的一对 → 粘上 → 记下规则" =====
splits = {word: list(word) for word in corpus}       # 起点：每个词拆成单个字
vocab = sorted({ch for word in corpus for ch in word})
merges = []
print(f"起点词表（{len(vocab)} 项）：{' '.join(vocab)}")
for step in range(1, 4):
    pairs = count_pairs(splits)
    (a, b), n = pairs.most_common(1)[0]
    print(f"\n第 {step} 轮：" + "  ".join(f"{x}+{y}={c}" for (x, y), c in pairs.most_common()))
    print(f"  → 最多的是 {a}+{b}（{n} 次），粘成「{a + b}」")
    merges.append((a, b))
    vocab.append(a + b)
    splits = {word: merge(tokens, a, b) for word, tokens in splits.items()}
    print("  现在的切法：" + "  ".join(show(t) for t in splits.values()))

print(f"\n合并规则：{' → '.join(f'{a}+{b}' for a, b in merges)}")
print(f"最终词表（{len(vocab)} 项）：{' '.join(vocab)}")


# ===== 查字典：拆成单个字，按规则的顺序一条条试 =====
def encode(word):
    tokens = list(word)
    for a, b in merges:
        tokens = merge(tokens, a, b)
    return tokens


print("\n=== 用规则切资料里没有的词 ===")
for word in ["推理片", "科幻小说集", "科幻迷"]:
    tokens = encode(word)
    unknown = [t for t in tokens if t not in vocab]
    warn = f"  ⚠ 词表里没有：{unknown}" if unknown else ""
    print(f"{word:<6}→ {show(tokens)}  共 {len(tokens)} 个 token{warn}")
