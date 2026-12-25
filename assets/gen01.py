"""生成 01 篇的生成循环图：python3 assets/gen01.py

第 1 轮的可能性来自 code/01-next-token/next_token.py 的真实输出（DeepSeek）：
有 52%、当然 28%、可以 5%，其余所有 token 加起来 15%。
"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, SOFT, TINT, W, arrow, box, save, text, title

o = []
title(o, "大模型是怎么写出一段回答的", "每写一个 token，就转一圈（以 DeepSeek 第 1 轮的真实数字为例）")

CX, BW = 320, 400
X0 = CX - BW / 2

# ① 当前前文
y = 96
box(o, X0, y, BW, 84, GRAY, fill=SOFT)
text(o, X0 + 18, y + 26, "① 当前的前文", 14, GRAY)
text(o, CX, y + 58, "顾客：有没有像《三体》这样的科幻小说？", 16, INK, 700, "middle")
arrow(o, CX, y + 86, CX, y + 112)

# ② 模型
y += 116
box(o, X0, y, BW, 74, BLUE)
text(o, CX, y + 32, "② 模型", 18, INK, 700, "middle")
text(o, CX, y + 56, "读完全部前文，给词表里每个 token 算一个可能性", 13, INK, anchor="middle")
arrow(o, CX, y + 76, CX, y + 102)

# ③ 可能性表：真实数字
y += 106
box(o, X0, y, BW, 150, GRAY, fill=SOFT)
text(o, X0 + 18, y + 26, "③ 可能性表（加起来正好 100%）", 14, GRAY)
rows = [("有", 52), ("当然", 28), ("可以", 5), ("其他所有", 15)]
for i, (tok, p) in enumerate(rows):
    ry = y + 44 + i * 26
    text(o, X0 + 96, ry + 14, tok, 14, INK, 700 if i == 0 else 400, "end")
    o.append(f'<rect x="{X0 + 108}" y="{ry}" width="{p * 4.2}" height="18" rx="4" fill="{BLUE if i == 0 else "#b8cbf3"}"/>')
    text(o, X0 + 116 + p * 4.2, ry + 14, f"{p}%", 14, INK, 700 if i == 0 else 400)
arrow(o, CX, y + 152, CX, y + 178)

# ④ 挑一个
y += 182
box(o, X0, y, BW, 54, GRAY, fill=SOFT)
text(o, CX, y + 34, "④ 挑一个：这里挑第一名 →「有」", 16, INK, 700, "middle")
arrow(o, CX, y + 56, CX, y + 80)

# 判断：是不是〔结束〕
y += 82
DY, DH, DW = y, 84, 230
o.append(f'<polygon points="{CX},{DY} {CX + DW / 2},{DY + DH / 2} {CX},{DY + DH} {CX - DW / 2},{DY + DH / 2}" '
         f'fill="{TINT[AMBER]}" stroke="{AMBER}" stroke-width="1.5"/>')
text(o, CX, DY + DH / 2 + 5, "是〔结束〕吗？", 15, INK, 700, "middle")
arrow(o, CX + DW / 2, DY + DH / 2, CX + DW / 2 + 40, DY + DH / 2)
text(o, CX + DW / 2 + 14, DY + DH / 2 - 10, "是", 13, GRAY)
box(o, CX + DW / 2 + 44, DY + DH / 2 - 26, 120, 52, GREEN)
text(o, CX + DW / 2 + 104, DY + DH / 2 + 6, "停，回答写完", 14, INK, 700, "middle")
arrow(o, CX, DY + DH, CX, DY + DH + 30)
text(o, CX + 10, DY + DH + 20, "否", 13, GRAY)

# ⑤ 接到前文后面
y = DY + DH + 34
box(o, X0, y, BW, 84, GRAY, fill=SOFT)
text(o, X0 + 18, y + 26, "⑤ 把它接到前文后面", 14, GRAY)
text(o, CX, y + 58, f'…科幻小说？ 助手：<tspan fill="{BLUE}">有</tspan>', 16, INK, 700, "middle")

# 回到 ① 的虚线：输入变长一个 token
LX = X0 - 46
o.append(f'<path d="M{X0},{y + 42} H{LX} V{96 + 42} H{X0 - 6}" fill="none" stroke="{GRAY}" stroke-width="1.6" '
         f'stroke-dasharray="6 5" marker-end="url(#ag)"/>')
o.append(f'<text x="{LX - 10}" y="{(y + 138) / 2}" font-size="13" fill="{GRAY}" text-anchor="middle" '
         f'transform="rotate(-90 {LX - 10} {(y + 138) / 2})">下一轮：前文变长一个 token</text>')

y += 116
text(o, CX, y, "模型只负责第 ② 步；挑哪个、要不要停、往后接，都是外面的程序在做", 13, GRAY, anchor="middle")
save("01-generation-loop", y + 26, o)
print("ok")
