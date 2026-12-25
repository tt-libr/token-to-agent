"""生成 02 篇的两张 BPE 图：python3 assets/gen02.py

合并过程在本脚本里按 code/02-bpe/bpe.py 的同一套规则现算，保证图和代码输出一致。
"""
from collections import Counter

from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, SOFT, TINT, W, arrow, box, save, text, title

corpus = {"科幻小说": 10, "推理小说": 6, "小说集": 4, "科幻片": 5}
WORDS = list(corpus)


def count_pairs(splits):
    pairs = Counter()
    for word, toks in splits.items():
        for a, b in zip(toks, toks[1:]):
            pairs[(a, b)] += corpus[word]
    return pairs


def merge(toks, a, b):
    out, i = [], 0
    while i < len(toks):
        if i < len(toks) - 1 and toks[i] == a and toks[i + 1] == b:
            out.append(a + b)
            i += 2
        else:
            out.append(toks[i])
            i += 1
    return out


# 方块：每个字约 22px 宽，左右各留 7px
CHAR, PAD, GAP, BH = 22, 7, 4, 32
STYLE = {  # 填充、描边、描边宽度、文字颜色
    "pair": (TINT[AMBER], AMBER, 2.5, INK),     # 这一轮要粘的那一对
    "new": (BLUE, BLUE, 1, "#ffffff"),          # 上一轮刚粘好的
    "old": ("#dce6fa", "#9db6ea", 1, INK),      # 更早粘好的
    "one": (SOFT, LINE, 1, INK),                # 单个字
}


def bw(tok):
    return len(tok) * CHAR + 2 * PAD


def word_width(toks):
    return sum(bw(t) for t in toks) + GAP * (len(toks) - 1)


def draw_word(o, x, y, toks, pair=None, newest=None):
    hit = set()
    if pair:
        for j in range(len(toks) - 1):
            if (toks[j], toks[j + 1]) == pair:
                hit |= {j, j + 1}
    for j, t in enumerate(toks):
        kind = "pair" if j in hit else "new" if t == newest else "old" if len(t) > 1 else "one"
        fill, stroke, sw, tc = STYLE[kind]
        o.append(f'<rect x="{x}" y="{y}" width="{bw(t)}" height="{BH}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        text(o, x + bw(t) / 2, y + 22, t, 16, tc, 600, "middle")
        x += bw(t) + GAP


def draw_row(o, y, splits, pair=None, newest=None):
    """一行画出 4 个词当前的切法，上面标出"词 ×次数"。"""
    widths = [word_width(splits[w]) for w in WORDS]
    gap = (W - 80 - sum(widths)) / 3
    x = 40
    for w, ww in zip(WORDS, widths):
        text(o, x + ww / 2, y + 12, f"{w} ×{corpus[w]}", 12, GRAY, anchor="middle")
        draw_word(o, x, y + 20, splits[w], pair, newest)
        x += ww + gap


# ========== 图 1：编字典 ==========
o = []
title(o, "编字典：BPE 一轮一轮地合并", "每一轮：数所有相邻的对 → 挑次数最多的一对 → 粘成一块")
splits = {w: list(w) for w in WORDS}
vocab_n = len({c for w in WORDS for c in w})
newest = None
y = 100
for step in range(1, 4):
    pairs = count_pairs(splits).most_common()
    (a, b), n = pairs[0]
    o.append(f'<rect x="24" y="{y}" width="{W - 48}" height="34" rx="8" fill="{SOFT}"/>')
    text(o, 40, y + 23, f"第 {step} 轮", 16, INK, 700)
    text(o, W - 40, y + 23, f"开始时词表 {vocab_n} 项", 13, GRAY, anchor="end")
    y += 44
    draw_row(o, y, splits, (a, b), newest)
    y += 66
    # 次数：只画前 4 名，其余省略
    top = pairs[:4]
    for k, ((x1, x2), c) in enumerate(top):
        ry = y + k * 24
        text(o, 150, ry + 14, f"{x1} + {x2}", 14, INK, 700 if k == 0 else 400, "end")
        o.append(f'<rect x="162" y="{ry}" width="{c * 13}" height="17" rx="4" fill="{BLUE if k == 0 else "#c8d6f5"}"/>')
        text(o, 170 + c * 13, ry + 14, c, 13, INK, 700 if k == 0 else 400)
    if len(pairs) > 4:
        text(o, 162, y + 4 * 24 + 12, f"……还有 {len(pairs) - 4} 对，次数更少", 12, GRAY)
        y += 20
    y += len(top) * 24 + 12
    text(o, 40, y + 4, f"{a} + {b} 最多（{n} 次）→ 粘成新 token「{a + b}」，词表 {vocab_n} → {vocab_n + 1} 项", 14, BLUE, 700)
    y += 30
    splits = {w: merge(t, a, b) for w, t in splits.items()}
    newest, vocab_n = a + b, vocab_n + 1

o.append(f'<rect x="24" y="{y}" width="{W - 48}" height="34" rx="8" fill="{TINT[GREEN]}"/>')
text(o, 40, y + 23, f"合并 3 轮，词表到 {vocab_n} 项，停", 16, INK, 700)
y += 44
draw_row(o, y, splits, None, newest)
y += 74
text(o, 40, y, "合并规则（按顺序记下）：① 小 + 说 → 小说　② 科 + 幻 → 科幻　③ 科幻 + 小说 → 科幻小说", 13, INK)
y += 30
lx = 40
for kind, label in [("pair", "本轮要粘的一对"), ("new", "上一轮刚粘好的"), ("old", "更早粘好的"), ("one", "单个字")]:
    fill, stroke, sw, _ = STYLE[kind]
    o.append(f'<rect x="{lx}" y="{y - 12}" width="16" height="16" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="{min(sw, 1.5)}"/>')
    text(o, lx + 22, y + 1, label, 12, GRAY)
    lx += 140
save("02-bpe-merges", y + 26, o)

# ========== 图 2：查字典 ==========
VOCAB = ["小", "幻", "推", "片", "理", "科", "说", "集", "小说", "科幻", "科幻小说"]   # 起点 8 个字 + 3 个合并出来的
RULES = [("小", "说"), ("科", "幻"), ("科幻", "小说")]
o = []
title(o, "查字典：用编好的规则切一个新词", "字典编好后就固定不变，之后每一次使用都只是“查”")
y = 98
box(o, 24, y, W - 48, 150, GRAY, fill=SOFT, rx=12)
text(o, 44, y + 28, "编好的字典（编字典阶段的产出）", 15, INK, 700)
text(o, 44, y + 52, "词表：编号 + token", 13, GRAY)
x = 44
for i, t in enumerate(VOCAB):
    w = max(36, bw(t))
    o.append(f'<rect x="{x}" y="{y + 62}" width="{w}" height="44" rx="5" fill="#ffffff" stroke="{LINE}"/>')
    text(o, x + w / 2, y + 77, i, 11, GRAY, anchor="middle")
    text(o, x + w / 2, y + 98, t, 15, INK, 600, "middle")
    x += w + 4
text(o, 44, y + 132, "合并规则：① 小 + 说　② 科 + 幻　③ 科幻 + 小说", 13, INK)
y += 176
text(o, 44, y, "新词「科幻小说集」（资料里从没出现过）", 16, INK, 700)
y += 16
toks = list("科幻小说集")
steps = [("拆成单个字", toks, None, "")]
for k, (a, b) in enumerate(RULES):
    new = merge(toks, a, b)
    steps.append((f"试规则 {'①②③'[k]} {a} + {b}", new, a + b, f"✓ 有「{a}」紧跟着「{b}」，粘上" if new != toks else "✗ 没有，跳过"))
    toks = new
for label, t, newest, note in steps:
    o.append(f'<line x1="44" y1="{y}" x2="{W - 44}" y2="{y}" stroke="{LINE}"/>')
    text(o, 44, y + 34, label, 14, INK)
    draw_word(o, 200, y + 12, t, None, newest)
    text(o, 200 + word_width(t) + 18, y + 34, note, 13, BLUE if note.startswith("✓") else GRAY)
    y += 52
o.append(f'<line x1="44" y1="{y}" x2="{W - 44}" y2="{y}" stroke="{LINE}"/>')
ids = [VOCAB.index(t) for t in toks]
text(o, 44, y + 34, "查词表换编号", 14, INK)
x = 200
for t, i in zip(toks, ids):
    o.append(f'<rect x="{x}" y="{y + 12}" width="{bw(t)}" height="{BH}" rx="5" fill="#ffffff" stroke="{INK}" stroke-width="1.5"/>')
    text(o, x + bw(t) / 2, y + 34, i, 16, INK, 700, "middle")
    text(o, x + bw(t) / 2, y + 60, t, 11, GRAY, anchor="middle")
    x += bw(t) + GAP
text(o, x + 14, y + 34, "，".join(f"[{t}] 是 {i} 号" for t, i in zip(toks, ids)), 13, GRAY)
y += 80
box(o, 24, y, W - 48, 64, BLUE, rx=12)
text(o, W / 2, y + 28, f"交给模型的只有：{ids}", 18, INK, 700, "middle")
text(o, W / 2, y + 50, "模型输出时方向相反：编号 → 查词表 → 拼回文字（解码）", 13, INK, anchor="middle")
y += 90
text(o, W / 2, y, "整个过程词表一项都没增加；资料里没见过这个词，照样切得出来，还复用了学过的「科幻小说」", 12, GRAY, anchor="middle")
save("02-bpe-encode", y + 24, o)
print("ok")
