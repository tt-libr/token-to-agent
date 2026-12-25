"""生成 13 篇的图：python3 assets/gen13.py

调价表的例子是书店的 4 家分店、4 本书。
"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, PURPLE, RED, save as _save

MUTED = "#8b949e"


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start"):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def save(name, h, o):
    _save(name, h, o)


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def box(o, x, y, w, h, fill="#f6f8fa", stroke=LINE, sw=1, rx=10, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def arrow(o, x1, y1, x2, y2, color=GRAY, mk="ag", w=2):
    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}" marker-end="url(#{mk})"/>')


# ========== 图 1：显存账 ==========
o = []
title(o, "微调一个 7B 模型，要多少显存", "不算中间结果；每个参数：本身 2 字节、梯度 2 字节、优化器笔记 12 字节")
X0, SC = 150, 3.5
rows = [("全量微调", [("参数本身", 14, BLUE), ("梯度", 14, AMBER), ("优化器笔记", 84, PURPLE)], "112 GB"),
        ("LoRA", [("参数本身", 14, BLUE), ("调价单", 0.3, GREEN)], "约 14.3 GB"),
        ("QLoRA", [("参数本身（压成 4 bit）", 3.5, BLUE), ("调价单", 0.3, GREEN)], "约 3.8 GB")]
y = 112
for name, segs, tot in rows:
    T(o, X0 - 14, y + 22, name, 15, INK, 700, "end")
    x = X0
    for lab, v, col in segs:
        w = max(v * SC, 3)
        o.append(f'<rect x="{x:.1f}" y="{y + 6}" width="{w:.1f}" height="26" fill="{col}" fill-opacity="0.8"/>')
        if w > 60:
            T(o, x + w / 2, y + 24, lab, 12, "#ffffff", 700, "middle")
        x += w
    T(o, 600, y + 24, tot, 13.5, INK, 700, "end")
    y += 56
for gb, lab in [(16, "16 GB 显卡"), (24, "24 GB 显卡")]:
    x = X0 + gb * SC
    o.append(f'<line x1="{x:.1f}" y1="104" x2="{x:.1f}" y2="{y - 8}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="4 3"/>')
T(o, X0 + 16 * SC - 4, y + 8, "16 GB", 12, RED, 700, "end")
T(o, X0 + 24 * SC + 4, y + 8, "24 GB 显卡", 12, RED, 700)
y += 28
lx = 150
for lab, col in [("参数本身", BLUE), ("梯度", AMBER), ("优化器笔记", PURPLE), ("调价单（LoRA 要练的）", GREEN)]:
    o.append(f'<rect x="{lx}" y="{y}" width="12" height="12" fill="{col}" fill-opacity="0.8"/>')
    T(o, lx + 18, y + 11, lab, 12, GRAY)
    lx += 30 + len(lab) * 12
y += 30
box(o, 40, y, 560, 80)
T(o, 56, y + 30, "• 冻住的参数不用存梯度和优化器笔记，每个只占 2 字节：省下的就是这两项", 13)
T(o, 56, y + 56, "• 再把冻住的参数压成 4 bit，就是 QLoRA，一张 16 GB 的显卡能练 7B 模型", 13)
save("13-memory", y + 102, o)

# ========== 图 2：调价表 ==========
o = []
title(o, "16 个数，用 8 个数就能记下", "调价表的每一格 = 分店倍数 × 每本书的涨幅")
CW, CH = 64, 36
GX, GY = 250, 168
T(o, GX + 2 * CW, GY - 52, "每本书的涨幅（4 个数）", 13, GREEN, 700, "middle")
for j, v in enumerate(["+1", "0", "+3", "0"]):
    box(o, GX + j * CW + 4, GY - 40, CW - 8, 28, "#e8f5ec", GREEN, 1.3, 6)
    T(o, GX + j * CW + CW / 2, GY - 21, v, 14, GREEN, 700, "middle")
T(o, GX - 92, GY - 8, "分店倍数", 13, BLUE, 700, "middle")
T(o, GX - 92, GY + 8, "（4 个数）", 12, BLUE, 400, "middle")
mult = [1, 2, 1, -1]
for i, m in enumerate(mult):
    box(o, GX - 60, GY + i * CH + 22 + 4, 44, CH - 8, "#eaf1fd", BLUE, 1.3, 6)
    T(o, GX - 38, GY + i * CH + 22 + 23, f"×{m}" if m > 0 else f"×({m})", 13, BLUE, 700, "middle")
base = [1, 0, 3, 0]
for i, m in enumerate(mult):
    T(o, GX - 70, GY + i * CH + 22 + 23, f"分店 {i + 1}", 12, GRAY, 400, "end")
    for j, b in enumerate(base):
        v = m * b
        x, yy = GX + j * CW, GY + i * CH + 22
        o.append(f'<rect x="{x}" y="{yy}" width="{CW}" height="{CH}" fill="{"#f6f8fa" if v == 0 else "#fff6e5"}" stroke="{LINE}"/>')
        T(o, x + CW / 2, yy + 23, f"{v:+d}" if v else "0", 14, INK, 700, "middle")
for j in range(4):
    T(o, GX + j * CW + CW / 2, GY + 4 * CH + 42, ["《三体》", "《球状闪电》", "《沙丘》", "《小王子》"][j], 11.5, GRAY, 400, "middle")
y = GY + 4 * CH + 64
box(o, 40, y, 560, 130)
T(o, 56, y + 28, "• 每一行都是「每本书的涨幅」的几倍：分店 2、《沙丘》= 3 × 2 = +6", 13)
T(o, 56, y + 54, "• 规律不止一种时，每多一种，就多记一组「涨幅 + 倍数」。规律的个数叫 r（秩）", 13)
T(o, 56, y + 80, "• 真实大小 4096 × 4096：每格单独定要 1678 万个数", 13)
T(o, 56, y + 106, "　r = 8 时只要 8 × (4096 + 4096) ≈ 6.6 万个，占 0.39%", 13)
save("13-lowrank", y + 152, o)

# ========== 图 3：怎么练、怎么用 ==========
o = []
title(o, "LoRA：价目表不动，只练调价单", "训练时两份一起用；练完可以合并，也可以单独存")
y = 100
box(o, 40, y, 560, 120, "#f6f8fa", LINE, 1.2)
T(o, 56, y + 26, "训练时", 15, INK, 700)
box(o, 70, y + 44, 160, 56, "#eaf1fd", BLUE, 1.5, 8)
T(o, 150, y + 68, "价目表（原参数）", 13, BLUE, 700, "middle")
T(o, 150, y + 88, "冻住，不改", 12, GRAY, 400, "middle")
T(o, 252, y + 78, "+", 22, INK, 700, "middle")
box(o, 274, y + 44, 160, 56, "#e8f5ec", GREEN, 1.5, 8)
T(o, 354, y + 68, "调价单（LoRA）", 13, GREEN, 700, "middle")
T(o, 354, y + 88, "开局全是 0，只练它", 12, GRAY, 400, "middle")
arrow(o, 444, y + 72, 470, y + 72)
T(o, 478, y + 68, "做题时用", 12.5, INK, 700)
T(o, 478, y + 86, "原价 + 调价", 12.5, INK, 700)
y += 140
for i, (h, lines, col, bg) in enumerate([
        ("用法一：合并", ["把调价写进价目表，", "得到一张新价目表", "模型一样大、一样快，", "看不出做过 LoRA"], BLUE, "#eaf1fd"),
        ("用法二：单独存调价单", ["一个原模型（约 15 GB）", "+ 书店客服的调价单（约 20 MB）", "+ 写书评的调价单（约 20 MB）", "要用哪个就装上哪份"], GREEN, "#e8f5ec")]):
    x = 40 + i * 290
    box(o, x, y, 270, 140, bg, col, 1.5)
    T(o, x + 16, y + 28, h, 14.5, col, 700)
    for j, ln in enumerate(lines):
        T(o, x + 16, y + 56 + j * 22, ln, 13, INK)
y += 156
box(o, 40, y, 560, 54)
T(o, 320, y + 33, "大小按 Qwen2.5-7B、q_proj 和 v_proj、r = 16 估算：约 505 万个参数", 13, GRAY, 400, "middle")
save("13-lora-use", y + 76, o)

