"""生成 07 篇的两张图：python3 assets/gen07.py

形状和可能性来自 code/07-build-gpt/anatomy.py 的真实输出（Qwen2.5-0.5B 基座版）。
"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, SOFT, TINT, W, arrow, box, save, text, title

# ========== 图 1：一句话的旅程 ==========
o = []
title(o, "一句话从进去到出来", "Qwen2.5-0.5B 读「《三体》是刘慈欣写的」，括号里是真实的形状")
CX, BW = 300, 380
X0 = CX - BW / 2
y = 96


def step(y, h, line1, line2, color=GRAY, fill=SOFT):
    box(o, X0, y, BW, h, color, fill=fill)
    text(o, CX, y + 26, line1, 15, INK, 700, "middle")
    if line2:
        text(o, CX, y + 48, line2, 13, GRAY, anchor="middle")


step(y, 58, "分词：切成 9 个 token，换成编号", "《 / 三 / 体 / 》/ 是 / 刘 / 慈 / 欣 / 写的")
arrow(o, CX, y + 60, CX, y + 84)
y += 88
step(y, 58, "查 embedding 表", "每个 token 取出一串 896 个数（9 × 896）", BLUE)
EMB_Y = y + 29
arrow(o, CX, y + 60, CX, y + 84)
y += 88
# 24 层
box(o, X0, y, BW, 164, AMBER, fill=TINT[AMBER])
text(o, CX, y + 28, "24 层，结构一样，参数各不相同", 15, INK, 700, "middle")
for i, (name, note) in enumerate([("注意力", "token 之间交换信息（开会）"), ("前馈网络", "每个 token 自己消化（回工位）")]):
    by = y + 44 + i * 46
    box(o, X0 + 24, by, BW - 48, 38, AMBER, fill="#ffffff")
    text(o, X0 + 44, by + 25, name, 14, INK, 700)
    text(o, X0 + BW - 44, by + 25, note, 13, GRAY, anchor="end")
text(o, CX, y + 152, "每层进出都是 9 × 896，形状一直不变", 12, GRAY, anchor="middle")
arrow(o, CX, y + 166, CX, y + 190)
y += 194
step(y, 58, "取最后一个位置", "「写的」那个位置的 896 个数，已经吸收了整句话")
arrow(o, CX, y + 60, CX, y + 84)
y += 88
step(y, 58, "和 embedding 表里每一行比一比", "做 151936 次点积，每个 token 得一个分", BLUE)
CMP_Y = y + 29
arrow(o, CX, y + 60, CX, y + 84)
y += 88
box(o, X0, y, BW, 112, GREEN)
text(o, CX, y + 26, "换成可能性表：下一个 token", 15, INK, 700, "middle")
for i, (tok, p) in enumerate([("科幻", 45.4), ("哪", 5.9), ("长", 5.1)]):
    ry = y + 42 + i * 22
    text(o, X0 + 110, ry + 13, tok, 13, INK, 700 if i == 0 else 400, "end")
    o.append(f'<rect x="{X0 + 120}" y="{ry}" width="{p * 4}" height="15" rx="3" fill="{GREEN if i == 0 else "#a9d5b4"}"/>')
    text(o, X0 + 128 + p * 4, ry + 12, f"{p}%", 12, INK)
# 同一张表：右侧虚线把两处连起来
RX = X0 + BW + 30
o.append(f'<path d="M{X0 + BW},{EMB_Y} H{RX} V{CMP_Y} H{X0 + BW + 6}" fill="none" stroke="{BLUE}" stroke-width="1.6" '
         f'stroke-dasharray="6 5" marker-end="url(#ab)"/>')
o.append(f'<text x="{RX + 14}" y="{(EMB_Y + CMP_Y) / 2}" font-size="13" fill="{BLUE}" font-weight="700" text-anchor="middle" '
         f'transform="rotate(90 {RX + 14} {(EMB_Y + CMP_Y) / 2})">同一张 embedding 表</text>')
save("07-gpt-overview", y + 136, o)

# ========== 图 2：一层里面 ==========
o = []
title(o, "放大其中一层", "每一步算出的都是「改动」，加回原稿，再交给下一步")
CX, BW = 280, 300
X0 = CX - BW / 2
MAIN_X = X0 + BW + 70          # 右边那条"原稿"直通线
y = 100
box(o, X0, y, BW, 44, GRAY, fill=SOFT)
text(o, CX, y + 28, "上一层交来的原稿（9 × 896）", 14, INK, 700, "middle")
TOP = y + 22


def add_node(y):
    o.append(f'<circle cx="{CX}" cy="{y}" r="14" fill="#ffffff" stroke="{INK}" stroke-width="1.5"/>')
    text(o, CX, y + 6, "+", 18, INK, 700, "middle")


arrow(o, CX, y + 46, CX, y + 70)
y += 74
box(o, X0, y, BW, 34, GRAY, fill="#ffffff")
text(o, CX, y + 23, "归一化：把数字调回合适的范围", 13, GRAY, anchor="middle")
arrow(o, CX, y + 36, CX, y + 56)
y += 60
box(o, X0, y, BW, 60, BLUE)
text(o, CX, y + 26, "注意力", 15, INK, 700, "middle")
text(o, CX, y + 48, "开会：每个 token 回头看前面的 token", 13, GRAY, anchor="middle")
arrow(o, CX, y + 62, CX, y + 82)
y += 100
add_node(y)
ADD1 = y
arrow(o, CX, y + 14, CX, y + 38)
y += 42
box(o, X0, y, BW, 34, GRAY, fill="#ffffff")
text(o, CX, y + 23, "归一化", 13, GRAY, anchor="middle")
arrow(o, CX, y + 36, CX, y + 56)
y += 60
box(o, X0, y, BW, 96, AMBER)
text(o, CX, y + 26, "前馈网络", 15, INK, 700, "middle")
text(o, CX, y + 48, "回工位：每个 token 自己消化，不看别人", 13, GRAY, anchor="middle")
text(o, CX, y + 76, "896 个数 → 展开成 4864 个 → 收回 896 个", 13, AMBER, 700, "middle")
arrow(o, CX, y + 98, CX, y + 118)
y += 136
add_node(y)
ADD2 = y
arrow(o, CX, y + 14, CX, y + 38)
y += 42
box(o, X0, y, BW, 44, GRAY, fill=SOFT)
text(o, CX, y + 28, "交给下一层（还是 9 × 896）", 14, INK, 700, "middle")
# 原稿直通线：从顶部绕到两个加号
for a, b in [(TOP, ADD1), (ADD1, ADD2)]:
    o.append(f'<path d="M{X0 + BW if a == TOP else CX + 14},{a} H{MAIN_X} V{b} H{CX + 18}" fill="none" stroke="{GREEN}" '
             f'stroke-width="2.2" marker-end="url(#an)"/>')
text(o, MAIN_X + 12, (TOP + ADD1) / 2, "原稿", 13, GREEN, 700)
text(o, MAIN_X + 12, (TOP + ADD1) / 2 + 18, "直接送过来", 12, GREEN)
text(o, MAIN_X + 12, (ADD1 + ADD2) / 2, "加过一次", 13, GREEN, 700)
text(o, MAIN_X + 12, (ADD1 + ADD2) / 2 + 18, "的原稿", 12, GREEN)
text(o, CX - 26, ADD1 + 5, "加回", 12, GREEN, 700, "end")
text(o, CX - 26, ADD2 + 5, "加回", 12, GREEN, 700, "end")
save("07-block", y + 70, o)
print("ok")
