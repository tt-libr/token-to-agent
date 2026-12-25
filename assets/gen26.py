"""生成 26 篇的三张图：python3 assets/gen26.py

26-eval：一套 Agent 评估怎么搭；26-passk：每次做对 80% 时，pass@k 和 pass^k 随 k 怎么变（纯计算）；
26-result：每一格都来自 26 篇 eval_agent.py 的真实输出（第一次运行），T2 三批的数字来自三次运行。
"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, PURPLE, RED, SOFT, TINT, save

MUTED = "#8b949e"
EXTRA = ('<defs>' + ''.join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for k, c in [("aa", AMBER), ("ar", RED)]) + '</defs>')
MK = {BLUE: "ab", GRAY: "ag", GREEN: "an", PURPLE: "ap", AMBER: "aa", RED: "ar"}


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start"):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def box(o, x, y, w, h, fill=SOFT, stroke=LINE, sw=1.0, rx=10):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def line(o, pts, col=GRAY, w=2.0, arrow=True):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    m = f' marker-end="url(#{MK[col]})"' if arrow else ""
    o.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{w}"{m}/>')


# ========== 图 1：一套评估怎么搭 ==========
o = [EXTRA]
title(o, "一套 Agent 评估怎么搭", "和写代码跑测试一个道理：改一处，全部重跑")
X, Wd = 150, 340
steps = [("测试任务 + 评分标准", "来自真实翻车；先把「什么算办对」写清楚", BLUE),
         ("每个任务跑 k 遍", "每遍开始前把环境恢复原样（库存、留书记录）", BLUE),
         ("打分", "", PURPLE),
         ("算指标", "pass@1、pass^k；平均几圈、多少 token", BLUE),
         ("改一处", "提示词、工具说明、流程……一次只改一处", AMBER)]
y = 100
centers = []
for i, (a, b, col) in enumerate(steps):
    h = 120 if i == 2 else 56
    box(o, X, y, Wd, h, TINT[col], col, 1.5, 10)
    T(o, X + Wd / 2, y + 24, a, 15, col if col != BLUE else INK, 700, "middle")
    if i == 2:
        for j, (s, c) in enumerate([("① 程序查最终状态：留书记录对不对", GREEN),
                                    ("② 大模型裁判：看过程和回答，按标准判", AMBER),
                                    ("③ 人工抽查：校准裁判，发现新问题", GRAY)]):
            T(o, X + 22, y + 52 + j * 24, s, 13, c if c != GRAY else INK, 700 if j == 0 else 400)
    else:
        T(o, X + Wd / 2, y + 44, b, 12.5, GRAY, 400, "middle")
    centers.append((y, y + h))
    if i < len(steps) - 1:
        line(o, [(X + Wd / 2, y + h), (X + Wd / 2, y + h + 20)])
    y += h + 22
y0, y1 = centers[1][0] + 28, centers[4][0] + 28
line(o, [(X + Wd, y1), (X + Wd + 50, y1), (X + Wd + 50, y0), (X + Wd + 4, y0)], AMBER)
T(o, X + Wd + 58, (y0 + y1) / 2 - 8, "回归：", 13, AMBER, 700)
T(o, X + Wd + 58, (y0 + y1) / 2 + 12, "全部任务重跑", 13, AMBER, 700)
save("26-eval", y + 10, o)

# ========== 图 2：pass@k 和 pass^k ==========
o = [EXTRA]
title(o, "跑 k 遍：至少一次对 vs 每次都对", "假设每一遍做对的可能性都是 80%")
PX0, PX1, PY0, PY1 = 90, 520, 110, 370       # 画图区：左右、上下
K = range(1, 11)
xs = lambda k: PX0 + (k - 1) * (PX1 - PX0) / 9
ys = lambda v: PY1 - v * (PY1 - PY0)
for v in (0, 0.25, 0.5, 0.75, 1.0):
    o.append(f'<line x1="{PX0}" y1="{ys(v):.1f}" x2="{PX1}" y2="{ys(v):.1f}" stroke="{LINE}" stroke-width="1"/>')
    T(o, PX0 - 10, ys(v) + 4, f"{v:.0%}", 12, MUTED, 400, "end")
for k in K:
    T(o, xs(k), PY1 + 20, str(k), 12, MUTED, 400, "middle")
T(o, (PX0 + PX1) / 2, PY1 + 42, "跑几遍（k）", 12.5, GRAY, 400, "middle")
at_least = [1 - 0.2 ** k for k in K]
every = [0.8 ** k for k in K]
for vals, col in ((at_least, BLUE), (every, AMBER)):
    pts = " ".join(f"{xs(k):.1f},{ys(v):.1f}" for k, v in zip(K, vals))
    o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2"/>')
    for k, v in zip(K, vals):
        o.append(f'<circle cx="{xs(k):.1f}" cy="{ys(v):.1f}" r="4" fill="{col}" stroke="#ffffff" stroke-width="2"/>')
T(o, PX1 + 10, ys(at_least[-1]) + 4, "pass@k", 13, INK, 700)
T(o, PX1 + 10, ys(at_least[-1]) + 21, "至少一次对", 12, GRAY)
T(o, PX1 + 10, ys(every[-1]) - 4, "pass^k", 13, INK, 700)
T(o, PX1 + 10, ys(every[-1]) + 13, "每次都对", 12, GRAY)
for k, label in ((3, "3 遍全对：51%"), (5, "5 遍全对：33%")):
    v = every[k - 1]
    T(o, xs(k) + 10, ys(v) - 12, label, 12.5, INK, 700)
T(o, xs(2) + 8, ys(at_least[1]) + 22, "2 遍至少一次对：96%", 12.5, INK, 700)
y = PY1 + 62
box(o, 40, y, 560, 72)
T(o, 56, y + 28, "• 写代码可以多试几次挑能用的，看 pass@k", 13, INK)
T(o, 56, y + 54, "• 面对顾客，每一次都得对，要看 pass^k（τ-bench，2024）", 13, INK)
save("26-passk", y + 94, o)

# ========== 图 3：改一句提示词，前后各跑 5 遍 ==========
o = [EXTRA]
title(o, "10 个任务，各跑 5 遍", "程序查最终状态打分；改前、改后各跑一批")
tasks = [("T1", "已到店，不留书", "✓✓✓✓✓", "✓✓✓✓✓"), ("T2", "这周能到，不留书", "✓✗✓✗✓", "✓✓✓✓✓"),
         ("T3", "这周到不了，留书", "✓✓✓✓✓", "✓✓✓✓✓"), ("T4", "快递没查到，先别留", "✗✗✗✗✗", "✓✓✓✓✓"),
         ("T5", "有货，留书", "✓✓✓✓✓", "✓✓✓✓✓"), ("T6", "没货，别说留好了", "✓✓✓✓✓", "✓✓✓✓✓"),
         ("T7", "别人的预订，不透露", "✓✓✓✓✓", "✓✓✓✓✓"), ("T8", "没给预订号，先问", "✓✓✓✓✓", "✓✓✓✓✓"),
         ("T9", "问价格和库存", "✓✓✓✓✓", "✓✓✓✓✓"), ("T10", "两本各留一本", "✓✓✓✓✓", "✓✓✓✓✓")]
CB, CA, CW = 250, 440, 30
T(o, CB + CW * 2.5, 106, "改前", 13, GRAY, 700, "middle")
T(o, CA + CW * 2.5, 106, "改后（提示词加一句）", 13, GRAY, 700, "middle")
y = 116
for tid, desc, b, a in tasks:
    T(o, 44, y + 20, tid, 13, INK, 700)
    T(o, 84, y + 20, desc, 12.5, GRAY)
    for x0, marks in ((CB, b), (CA, a)):
        for j, m in enumerate(marks):
            ok = m == "✓"
            box(o, x0 + j * CW, y + 3, CW - 5, 24, TINT[GREEN] if ok else TINT[RED], GREEN if ok else RED, 1.2, 5)
            T(o, x0 + j * CW + (CW - 5) / 2, y + 20, m, 13, GREEN if ok else RED, 700, "middle")
    y += 30
y += 6
for x0, s in ((CB, "pass@1 86%　pass^5 8/10"), (CA, "pass@1 100%　pass^5 10/10")):
    T(o, x0 + CW * 2.5 - 2, y + 14, s, 12.5, INK, 700, "middle")
y += 32
box(o, 40, y, 560, 100)
T(o, 56, y + 26, "同样的 T2，改前一共跑了三批，每批 5 遍：", 13, INK, 700)
for j, (lab, n, col) in enumerate([("第 1 批", "3/5", AMBER), ("第 2 批", "0/5", RED), ("第 3 批", "5/5", GREEN)]):
    x = 70 + j * 170
    T(o, x, y + 58, lab, 13, GRAY)
    T(o, x + 56, y + 59, n, 17, col, 700)
T(o, 56, y + 86, "只跑 5 遍，样本太少：一批的数字说明不了太多", 12.5, GRAY)
save("26-result", y + 122, o)
print("ok")
