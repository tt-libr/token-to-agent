"""生成 24 篇的三张图：python3 assets/gen24.py"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, PURPLE, SOFT, W, arrow, box, save, text, title

# ========== 图 1：全部重发 vs 只带最近 5 轮 ==========
# 数据是文章第二节的算术：每轮对话约 100 个 token，第 n 轮全部重发要发 100n 个，只带最近 5 轮最多发 500 个
ROUNDS = range(1, 21)
full = [100 * n for n in ROUNDS]
recent = [100 * min(n, 5) for n in ROUNDS]

o = []
title(o, "全部重发 vs 只带最近 5 轮", "假设每轮对话约 100 个 token：第 n 轮要发出去的前文有多长")
# 图例：两个系列各一个色块 + 名字（文字用正文颜色，不用系列色）
for i, (color, name) in enumerate([(BLUE, "全部重发"), (AMBER, "只带最近 5 轮")]):
    lx = 200 + i * 140
    o.append(f'<rect x="{lx}" y="96" width="14" height="14" rx="3" fill="{color}"/>')
    text(o, lx + 20, 108, name, 14, INK)

PX0, PX1, PY0, PY1 = 80, 610, 420, 140         # 绘图区：x 从左到右，y 从下（0）到上（2000）
ymax = 2000
py = lambda v: PY0 - v / ymax * (PY0 - PY1)
for v in (0, 500, 1000, 1500, 2000):            # 浅色网格线，数值放左边
    o.append(f'<line x1="{PX0}" y1="{py(v)}" x2="{PX1}" y2="{py(v)}" stroke="{LINE if v else GRAY}" stroke-width="{1.2 if v == 0 else 1}"/>')
    text(o, PX0 - 10, py(v) + 4, v, 12, GRAY, anchor="end")
text(o, PX0 - 10, PY1 - 16, "token", 12, GRAY, anchor="end")

GW = (PX1 - PX0) / 20
BW = 10
for i, n in enumerate(ROUNDS):
    gx = PX0 + i * GW + (GW - 2 * BW - 2) / 2
    for j, (vals, color) in enumerate([(full, BLUE), (recent, AMBER)]):
        x, top = gx + j * (BW + 2), py(vals[i])  # 两根柱子之间留 2px 白缝
        h = PY0 - top
        r = min(4, h)                            # 柱顶 4px 圆角，底部贴着基线是直角
        o.append(f'<path d="M{x},{PY0} V{top + r} Q{x},{top} {x + r},{top} H{x + BW - r} Q{x + BW},{top} {x + BW},{top + r} V{PY0} Z" fill="{color}"/>')
    if n in (1, 5, 10, 15, 20):
        text(o, gx + BW + 1, PY0 + 20, f"第 {n} 轮", 12, GRAY, anchor="middle")

# 只给两个关键点标数，不在每根柱子上写数字
text(o, PX1 - 6, py(2000) - 8, "2000", 12, INK, 700, "end")
text(o, PX1 + 2, py(500) - 8, "500", 12, INK, 700, "end")

y = PY0 + 52
box(o, 60, y, 250, 62, BLUE)
text(o, 185, y + 26, "20 轮合计：21000 个 token", 15, INK, 700, "middle")
text(o, 185, y + 48, "越聊越贵，迟早超过上限", 13, GRAY, anchor="middle")
box(o, 330, y, 250, 62, AMBER)
text(o, 455, y + 26, "20 轮合计：9000 个 token", 15, INK, 700, "middle")
text(o, 455, y + 48, "每轮封顶 500，但早先的话丢了", 13, GRAY, anchor="middle")
text(o, W / 2, y + 92, "聊天记录本身只有 2000 个 token，前面的内容每一轮都要重新付一次钱", 13, GRAY, anchor="middle")
save("24-resend", y + 116, o)

# ========== 图 2：一次请求的前文，由几块拼起来 ==========
o = []
title(o, "一次请求的前文，由几块拼起来", "顺序也有讲究：不常变的放前面，最要紧的别夹在中间")
blocks = [
    ("系统提示词 + 书目", GRAY, "不常变，放最前面，能用上缓存"),
    ("顾客要点：不想要的书、当前预留", PURPLE, "最要紧、类别固定，整份替换"),
    ("较早对话的摘要", AMBER, "兜住要点以外的内容"),
    ("最近 6 轮对话原文", BLUE, "原样保留，细节都在"),
    ("顾客这一轮的新问题", GREEN, "放在最后"),
]
x0, bw, bh, gap, y = 60, 300, 50, 10, 120
text(o, x0 + bw / 2, y - 8, "发给模型的前文（从上往下读）", 14, INK, 700, "middle")
y += 4
for label, color, note in blocks:
    box(o, x0, y, bw, bh, color, rx=8)
    text(o, x0 + bw / 2, y + 31, label, 15, INK, 700, "middle")
    o.append(f'<line x1="{x0 + bw + 8}" y1="{y + bh / 2}" x2="{x0 + bw + 26}" y2="{y + bh / 2}" stroke="{LINE}" stroke-width="1.5"/>')
    text(o, x0 + bw + 32, y + 31, note, 13, GRAY)
    y += bh + gap
y += 14
box(o, x0, y, bw, 46, GRAY, fill="#ffffff", rx=8, dash=True)
text(o, x0 + bw / 2, y + 29, "更早的对话原文：已压成摘要，不再发送", 14, GRAY, anchor="middle")
save("24-context", y + 76, o)

# ========== 图 3：长期记忆：存在外面，下次取回 ==========
o = []
title(o, "长期记忆：存在外面，下次取回", "模型本身什么都没变；存、改、取，全是程序在做")
y = 110
box(o, 40, y, 260, 128, BLUE)
text(o, 170, y + 32, "这次对话结束", 17, BLUE, 700, "middle")
for j, s in enumerate(["让模型按固定格式整理", "值得记的：读过的书、喜欢的类型", "不记：身份证号、库存、价格"]):
    text(o, 170, y + 62 + j * 24, s, 13, INK, anchor="middle")
arrow(o, 302, y + 64, 336, y + 64)
box(o, 340, y, 260, 128, PURPLE)
text(o, 470, y + 32, "顾客档案（按顾客分开存）", 16, PURPLE, 700, "middle")
for j, s in enumerate(["读过的书：三体、球状闪电、白夜行", "（只追加）", "喜欢的类型：推理（12-05 更新）"]):
    text(o, 470, y + 62 + j * 24, s, 13, GRAY if j == 1 else INK, anchor="middle")
arrow(o, 470, y + 130, 470, y + 170)
y += 174
box(o, 340, y, 260, 128, GREEN)
text(o, 470, y + 32, "下次对话开始", 17, GREEN, 700, "middle")
for j, s in enumerate(["档案短：每次都放进前文开头", "记录多：按这次的问题", "检索最相关的几条（就是 RAG）"]):
    text(o, 470, y + 62 + j * 24, s, 13, INK, anchor="middle")
arrow(o, 338, y + 64, 302, y + 64)
box(o, 40, y, 260, 128, GRAY, fill=SOFT)
text(o, 170, y + 32, "模型", 17, INK, 700, "middle")
for j, s in enumerate(["看着前文里的档案回答", "比如不再推荐读过的书", "参数一个都没变"]):
    text(o, 170, y + 62 + j * 24, s, 13, INK, anchor="middle")
save("24-longterm", y + 158, o)
print("ok")
