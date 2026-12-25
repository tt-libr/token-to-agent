"""生成 17 篇的图：python3 assets/gen17.py

门槛图的数据读自 code/17-rag/scores.json（mini_rag.py 跑出来的真实相似度）。
"""
import json
import random
from pathlib import Path

from figlib import BLUE, GRAY, GREEN, INK, LINE, RED, TINT, save

HERE = Path(__file__).resolve().parent
MUTED = "#8b949e"


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start", halo=False):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # halo：文字外面描一圈白边，压在虚线上也看得清
    h = ' stroke="#ffffff" stroke-width="5" paint-order="stroke"' if halo else ""
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}"{h}>{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


# ========== 图 1：完整链路 ==========
o = []
title(o, "RAG 的完整链路：先建资料柜，再按需查找", "「查」靠 embedding 模型，「答」靠大模型，是两个模型")
stages = [
    (BLUE, "阶段一：建资料柜（提前做；资料更新时再做）",
     [("① 读资料", "书目、店铺规定"), ("② 切块", "一块讲一件事"), ("③ 变坐标", "embedding 模型"), ("④ 存起来", "原文 + 向量")]),
    (GREEN, "阶段二：回答问题（每次提问都做）",
     [("⑤ 问题变坐标", "用同一个模型"), ("⑥ 找最近的", "取前几块，过门槛"), ("⑦ 拼 prompt", "资料在前，问题在后"), ("⑧ 大模型回答", "照着资料答")]),
]
y = 96
for color, head, steps in stages:
    o.append(f'<rect x="40" y="{y}" width="560" height="134" rx="12" fill="{TINT[color]}" stroke="{color}" stroke-width="1.5"/>')
    T(o, 56, y + 28, head, 15, color, 700)
    for k, (a, b) in enumerate(steps):
        x = 56 + k * 136
        o.append(f'<rect x="{x}" y="{y + 42}" width="118" height="74" rx="10" fill="#ffffff" stroke="{color}" stroke-width="1.2"/>')
        T(o, x + 59, y + 72, a, 13.5, INK, 700, "middle")
        T(o, x + 59, y + 98, b, 11.5, GRAY, 400, "middle")
        if k < 3:
            o.append(f'<line x1="{x + 120}" y1="{y + 79}" x2="{x + 134}" y2="{y + 79}" stroke="{GRAY}" stroke-width="2" marker-end="url(#ag)"/>')
    y += 150
o.append(f'<rect x="40" y="{y}" width="560" height="104" rx="12" fill="#f6f8fa" stroke="{LINE}"/>')
for i, s in enumerate(["• embedding：把一段话变成「意思地图」上的坐标，意思越近，坐标越近",
                       "• 大模型只看到挑出来的那几块，资料再多也不会全塞进去",
                       "• 查错了，大模型再聪明也答不对；换了 embedding 模型，资料柜要重建"]):
    T(o, 58, y + 30 + i * 28, s, 13, INK)
save("17-pipeline", y + 128, o)

# ========== 图 2：门槛 ==========
data = json.loads((HERE.parent / "code" / "17-rag" / "scores.json").read_text(encoding="utf-8"))
o = []
title(o, "门槛设在哪：拿自己的数据试出来", f"6 个问题 × 22 块资料，一共 {len(data)} 个相似度（bge-small-zh-v1.5）")
X0, X1, LO, HI = 70, 600, 0.1, 0.85


def px(v):
    return X0 + (v - LO) / (HI - LO) * (X1 - X0)


rows = [("✓ 能回答问题的块", GREEN, [d for d in data if d["relevant"]], 140),
        ("✗ 回答不了的块", RED, [d for d in data if not d["relevant"] and d["question"] != "你们老板叫什么名字？"], 236),
        ("✗「老板叫什么」：资料里根本没有", MUTED, [d for d in data if d["question"] == "你们老板叫什么名字？"], 332)]
random.seed(0)
# 门槛线先画，点和文字盖在上面
xt = px(0.40)
o.append(f'<line x1="{xt:.1f}" y1="96" x2="{xt:.1f}" y2="384" stroke="{BLUE}" stroke-width="2" stroke-dasharray="5 4"/>')
T(o, xt + 6, 106, "门槛 0.40", 13, BLUE, 700)
for name, color, pts, cy in rows:
    T(o, 40, cy - 30, f"{name}（{len(pts)} 个）", 14, color, 700, halo=True)
    for d in pts:
        jitter = random.uniform(-12, 12) if len(pts) > 10 else 0
        o.append(f'<circle cx="{px(d["score"]):.1f}" cy="{cy + jitter:.1f}" r="6" fill="{color}" fill-opacity="{0.85 if len(pts) <= 10 else 0.45}" stroke="#ffffff" stroke-width="1"/>')
# 两个值得标出来的点
mon = next(d for d in data if d["question"].startswith("周一") and d["id"] == "R01")
T(o, px(mon["score"]) - 6, 168, f"营业时间 {mon['score']:.3f}（周一那题，没进前 3）", 12, GREEN, 700, "start", halo=True)
top_irr = max(rows[1][2], key=lambda d: d["score"])
T(o, px(top_irr["score"]), 268, f"最高 {top_irr['score']:.3f}", 12, RED, 700, "middle")
boss = max(rows[2][2], key=lambda d: d["score"])
T(o, px(boss["score"]), 362, f"最高 {boss['score']:.3f}", 12, GRAY, 700, "middle")
# 门槛线和坐标轴
o.append(f'<line x1="{X0}" y1="396" x2="{X1}" y2="396" stroke="{GRAY}" stroke-width="1.5"/>')
for v in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]:
    o.append(f'<line x1="{px(v):.1f}" y1="396" x2="{px(v):.1f}" y2="402" stroke="{GRAY}"/>')
    T(o, px(v), 420, f"{v:.1f}", 12, MUTED, 400, "middle")
y = 440
o.append(f'<rect x="40" y="{y}" width="560" height="104" rx="12" fill="#f6f8fa" stroke="{LINE}"/>')
for i, s in enumerate([f"• 0.40 挡住了「老板叫什么」的全部 22 块，程序直接说不清楚，不调大模型",
                       f"• 回答不了的块最高到 {top_irr['score']:.3f}，比好几块有用的还高，门槛挡不住",
                       "• 门槛只挡得住「完全不沾边」的；长得像但答不了的，要靠后面的办法"]):
    T(o, 58, y + 30 + i * 28, s, 13, INK)
save("17-threshold", y + 128, o)
