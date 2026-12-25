"""生成 11 篇的两张图：python3 assets/gen11.py

图 1 是手算示意（β 取 1，数字可以按公式验算）。
图 2 的数字来自 code/11-dpo/dpo_real.py 的真实输出。
"""
import math

from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, RED, save as _save

MUTED = "#8b949e"
def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start"):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def save(name, h, o):
    _save(name.replace(".svg", ""), h, o)


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def box(o, x, y, w, h, fill="#f6f8fa", stroke=LINE, sw=1, rx=10):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def arrow(o, x1, y1, x2, y2, color=GRAY, mk="ag", w=2):
    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}" marker-end="url(#{mk})"/>')



# ========== 图 1：DPO 一条数据走一遍训练 ==========
o = []
title(o, "DPO：一条数据，走一遍训练", "顾客问「有没有像《三体》这样的科幻小说？」，店长选了 A，没选 B")
y = 100
T(o, 40, y + 14, "① 前向：把 A、B 各读一遍，查出每一块的可能性", 15, INK, 700)
y += 30
for lab, toks, ps, tot, col in [("A（店长选的）", ["有", "推荐", "《球状闪电》"], [60, 50, 20], "6%", GREEN),
                                ("B（没选的）", ["有", "推荐", "《三体》"], [60, 50, 40], "12%", RED)]:
    T(o, 52, y + 33, lab, 13.5, col, 700)
    x = 160
    for t, p in zip(toks, ps):
        w = 64 if len(t) < 3 else 110
        box(o, x, y + 8, w, 40, "#f6f8fa", LINE, 1, 6)
        T(o, x + w / 2, y + 24, t, 12.5, INK, 700, "middle")
        T(o, x + w / 2, y + 41, f"{p}%", 12, GRAY, 400, "middle")
        x += w + 6
    T(o, x + 10, y + 33, f"连乘 = {tot}", 13.5, INK, 700)
    y += 50
T(o, 52, y + 18, "这是参考模型读出来的。训练中的模型一开始是它的复制品，读出来一模一样", 12.5, GRAY)
y += 40
T(o, 40, y + 14, "② 算损失：倍数取对数当分数，再和训练奖励模型一样", 15, INK, 700)
y += 28
cards = [("刚开始", ["A：6% ÷ 6% = 1 倍 → 0 分", "B：12% ÷ 12% = 1 倍 → 0 分", "分差 0 → A 更好 50%", "损失 0.69"], GRAY, "#f6f8fa"),
         ("练了一段", ["A：12% ÷ 6% = 2 倍 → +0.69 分", "B：6% ÷ 12% = 0.5 倍 → −0.69 分", "分差 1.39 → A 更好 80%", "损失 0.22"], GREEN, "#e8f5ec")]
for i, (h, lines, col, bg) in enumerate(cards):
    x = 40 + i * 290
    box(o, x, y, 270, 136, bg, col, 1.5)
    T(o, x + 16, y + 26, h, 14.5, col, 700)
    for j, ln in enumerate(lines):
        T(o, x + 16, y + 52 + j * 22, ln, 12.5, INK, 700 if j == 3 else 400)
arrow(o, 312, y + 68, 328, y + 68, GREEN, "an")
y += 150
T(o, 40, y + 14, "③ 反向传播 ④ 改参数：只改训练中的模型", 15, INK, 700)
T(o, 52, y + 38, "A 里每一块往上推，B 里每一块往下压。「有」「推荐」两边都有，一推一压正好抵消，", 12.5, INK)
T(o, 52, y + 58, "真正被改的是分叉的地方：《球状闪电》从 20% 推到 40%，《三体》从 40% 压到 20%", 12.5, INK)
y += 76
box(o, 40, y, 560, 78)
T(o, 56, y + 28, "倍数 = 训练中的模型写出它的可能性 ÷ 参考模型写出它的可能性", 13)
T(o, 56, y + 54, "分 = β × ln(倍数)，这里 β 取 1：不变 0 分，翻倍 +0.69，减半 −0.69。学名叫隐式奖励", 13)
save("11-dpo-step.svg", y + 100, o)

# ========== 图 2：真实模型练一次 DPO ==========
A = [1, 232, 987, 708, 305, 97.6, 21.8, 3.07, 0.208]
B = [1, 0.57, 0.0959, 0.008, 0.000483, 1.89e-05, 3.25e-07, 1.18e-09, 2.83e-13]
LOSS = [0.693, 0.437, 0.334, 0.278, 0.234, 0.193, 0.153, 0.108, 0.063]
o = []
title(o, "真实模型练一次 DPO：A 先涨后跌", "Qwen2.5-0.5B-Instruct，同一条数据反复练 8 步")
X0, X1, PY0, PY1 = 92, 560, 380, 120
LO, HI = -14, 4
sx = lambda s: X0 + s / 8 * (X1 - X0)
sy = lambda v: PY0 - (math.log10(v) - LO) / (HI - LO) * (PY0 - PY1)
for e in range(LO, HI + 1, 2):
    o.append(f'<line x1="{X0}" y1="{sy(10 ** e):.1f}" x2="{X1}" y2="{sy(10 ** e):.1f}" stroke="#eef1f4"/>')
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    lab = "1 倍" if e == 0 else f"10{sup}"
    T(o, X0 - 8, sy(10 ** e) + 4, lab, 11.5, MUTED, 400, "end")
o.append(f'<line x1="{X0}" y1="{sy(1):.1f}" x2="{X1}" y2="{sy(1):.1f}" stroke="{GRAY}" stroke-dasharray="4 3"/>')
for s in range(9):
    T(o, sx(s), PY0 + 20, s, 12, MUTED, 400, "middle")
T(o, (X0 + X1) / 2, PY0 + 42, "训练步数", 13, GRAY, 400, "middle")
T(o, X0 - 8, PY1 - 16, "和训练前比的倍数（对数刻度）", 13, GRAY)
for vals, col, name in [(A, GREEN, "A 选中的"), (B, RED, "B 没选的")]:
    pts = " ".join(f"{sx(s):.1f},{sy(v):.1f}" for s, v in enumerate(vals))
    o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.5"/>')
    for s, v in enumerate(vals):
        o.append(f'<circle cx="{sx(s):.1f}" cy="{sy(v):.1f}" r="4" fill="{col}" stroke="#ffffff" stroke-width="1.5"/>')
    T(o, sx(8) + 10, sy(vals[-1]) + 4, name, 12.5, col, 700)
T(o, sx(2), sy(987) - 12, "第 2 步 987 倍", 12, GREEN, 700, "middle")
T(o, sx(8) - 4, sy(0.208) + 22, "0.208 倍", 12, GREEN, 700, "end")
T(o, sx(8) - 12, sy(2.83e-13) + 22, "2.83e-13 倍", 12, RED, 700, "end")
y = PY0 + 64
box(o, 40, y, 560, 100)
T(o, 56, y + 28, f"损失一路下降：{LOSS[0]} → {LOSS[2]} → {LOSS[5]} → {LOSS[8]}", 13.5, INK, 700)
T(o, 56, y + 54, "可 A 从第 3 步起往回掉，第 8 步只剩训练前的 0.2 倍；B 跌得更狠，所以分差照样拉开", 13)
T(o, 56, y + 78, "DPO 只看分差，不管 A 自己是升是降", 13)
save("11-dpo-real.svg", y + 122, o)
print("ok")
