"""生成 15 篇的图：python3 assets/gen15.py

两张图的数字都来自 code/15-prompt/prob_table.py 的真实输出（Qwen2.5-1.5B-Instruct）。
"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, save

MUTED = "#8b949e"
OTHER = "#b6bec8"


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start"):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def rect(o, x, y, w, h, fill, rx=3):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"/>')


def panel(o, x, y, w, h):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#f6f8fa" stroke="{LINE}"/>')


# ========== 图 1：给了例子，表就变了 ==========
o = []
title(o, "prompt 改的是可能性表", "Qwen2.5-1.5B-Instruct 给留言分类，写第一个 token 时的真实可能性（前 3 名）")
T(o, 40, 112, "留言：上次买的书缺了好几页，怎么办？", 15, INK, 700)
X0, SC = 150, 9
y = 132
cases = [
    ("不给例子：只写「把留言分成找书、预订、投诉、其他」", MUTED,
     [("根据", 26.4), ("投诉", 20.8), ("这个", 14.0)],
     "回答：根据您提供的留言内容，可以将该留言分类为……（又写了两句理由）"),
    ("先给 4 个「留言：……类别：……」的例子", GREEN,
     [("类别", 38.0), ("投诉", 34.0), ("找", 17.1)],
     "回答：类别：投诉"),
]
for head, col, bars, ans in cases:
    T(o, 40, y + 18, head, 14, col if col != MUTED else GRAY, 700)
    y += 30
    for lab, v in bars:
        T(o, X0 - 12, y + 17, lab, 14, INK, 400, "end")
        rect(o, X0, y + 3, v * SC, 20, col)
        T(o, X0 + v * SC + 8, y + 18, f"{v:g}%", 13, INK, 700)
        y += 28
    T(o, X0, y + 16, ans, 13, GRAY)
    y += 40
panel(o, 40, y, 560, 56)
T(o, 320, y + 34, "给了例子，最可能的续写就变成：照着例子的格式填一个词，然后停下", 14, INK, 700, "middle")
save("15-tables", y + 80, o)

# ========== 图 2：温度 ==========
o = []
title(o, "温度：抽签之前，先把表调一调", "「推荐一本科幻小说，一句话说理由。」第一个 token 的真实可能性")
X0, WBAR = 40, 560
COLS = [("推荐", BLUE), ("我", AMBER), ("《", GREEN)]
# 图例：颜色只是辅助，条上和图例里都写了 token
lx = 40
for lab, c in COLS + [("其他 15 万个 token", OTHER)]:
    rect(o, lx, 98, 14, 14, c)
    T(o, lx + 20, 110, lab, 13, INK)
    lx += 20 + 14 * len(lab) + 24 if lab != "其他 15 万个 token" else 0
rows = [("温度 0.5", "保守：差距拉大，几乎只剩第一名", [94.8, 3.4, 1.8], 1, 0.0),
        ("温度 1", "原样", [71.0, 13.4, 9.7], 3, 5.8),
        ("温度 2", "大胆过头：第一名「推荐」只剩 10.2%", [10.2, 4.4, 3.8], 13599, 81.7)]
y = 132
for name, note, vals, keep, rest in rows:
    T(o, X0, y + 18, name, 17, INK, 700)
    T(o, X0 + 92, y + 17, note, 13.5, GRAY)
    y += 28
    x = X0
    for (lab, c), v in zip(COLS, vals):
        w = WBAR * v / 100
        rect(o, x, y, w, 34, c, 0)
        s = f"{lab} {v:g}%"
        # 估一下字宽（汉字约 14、其余约 8），放得下才写在条里
        if w >= sum(14 if ord(ch) > 127 else 8 for ch in s) + 8:
            T(o, x + w / 2, y + 22, s, 14, "#ffffff", 700, "middle")
        x += w
    # rest 直接用 prob_table.py 打印的数，不用四舍五入后的 vals 相减，免得差 0.1
    rect(o, x, y, X0 + WBAR - x, 34, OTHER, 0)
    if rest >= 8:
        T(o, (x + X0 + WBAR) / 2, y + 22, f"其他 {rest:.1f}%", 14, INK, 700, "middle")
    y += 34
    T(o, X0, y + 20, f"top-p = 0.9：从第一名往下加够 90%，要留下 {keep} 个 token", 13, GRAY)
    y += 44
panel(o, 40, y, 560, 112)
for i, s in enumerate(["• 温度 0：不抽签，每次挑第一名。问两次，回答一字不差",
                       "• 温度 2 抽一次：「操控卡网憩民愈旺品尝pellier啦……」",
                       "• top-p 先砍掉尾巴再抽签：排在很靠后的怪 token，砍掉了就抽不到"]):
    T(o, 60, y + 32 + i * 30, s, 14, INK)
save("15-temperature", y + 136, o)
