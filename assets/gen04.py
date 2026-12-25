"""生成 04 篇的三张图：python3 assets/gen04.py

图 1 的可能性来自 code/04-learning/random_vs_trained.py 的真实输出（Qwen2.5-0.5B）：
「《三体》是刘慈欣写的」后面，科幻 45.4%、哪 5.9%、长 5.1%。
图 2、图 3 的数字由第三、四节的算式直接算出，和 gradient_descent.py 的输出一致。
"""
import subprocess

from figlib import CHROME, FONT as F, HERE

BLUE, AMBER, GREEN, RED, INK, GRAY, LINE = "#3b6fd8", "#c97a12", "#2a8a3e", "#cf4a42", "#1f2328", "#57606a", "#d0d7de"
# 这组图的箭头颜色比 figlib 多两种（橙、红），所以自带一份 marker 定义
DEFS = "<defs>" + "".join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
    for k, c in [("ag", GRAY), ("ab", BLUE), ("aa", AMBER), ("an", GREEN), ("ar", RED)]) + "</defs>"


def save(name, h, body):
    svg_path = HERE / f"{name}.svg"
    svg_path.write_text("\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{h}" viewBox="0 0 640 {h}" {F}>',
                                   DEFS, f'<rect width="640" height="{h}" rx="16" fill="#ffffff"/>'] + body + ["</svg>"]), encoding="utf-8")
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size=640,{h}", f"--screenshot={HERE / (name + '.png')}", svg_path.as_uri()],
                   check=True, capture_output=True)


def T(o, x, y, s, size=15, color=INK, weight=400, anchor="start"):
    o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def arrow(o, x1, y1, x2, y2, color=GRAY, mk="ag", w=2, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"{d} marker-end="url(#{mk})"/>')


# ========== 图 1：训练的一步 ==========
o = []
title(o, "训练的一步：做题 → 判卷 → 追责 → 修改", "以「《三体》是刘慈欣写的」→ 科幻 为例（Qwen2.5-0.5B 的真实数字）")
L, W = 110, 470
o.append(f'<rect x="{L}" y="92" width="{W}" height="56" rx="10" fill="#ffffff" stroke="{INK}" stroke-width="1.5"/>')
T(o, L + W / 2, 116, "输入：《三体》是刘慈欣写的", 18, INK, 700, "middle")
T(o, L + W / 2, 138, "正确答案（就是原文里的下一个词）：科幻", 13, GRAY, 400, "middle")
arrow(o, L + W / 2, 148, L + W / 2, 170)
stages = [
    ("① 前向传播", "做题", BLUE, "#eaf1fd", 150),
    ("② 损失", "判卷", RED, "#fdeceb", 92),
    ("③ 反向传播", "追责", AMBER, "#fff6e5", 92),
    ("④ 优化器", "修改", GREEN, "#e8f5ec", 92),
]
y = 172
tops = []
for i, (name, verb, col, bg, h) in enumerate(stages):
    tops.append(y)
    o.append(f'<rect x="{L}" y="{y}" width="{W}" height="{h}" rx="10" fill="{bg}" stroke="{col}" stroke-width="2"/>')
    T(o, L + 18, y + 28, name, 17, INK, 700)
    T(o, L + W - 18, y + 28, verb, 15, col, 700, "end")
    if i == 0:
        T(o, L + 18, y + 54, "查 embedding 表 → 各层加工 → 可能性表：", 14)
        for j, (wd, p) in enumerate([("科幻", 45), ("哪", 6), ("长", 5), ("其他", 44)]):
            bx = L + 18 + j * 112
            T(o, bx, y + 86, wd, 14, INK, 700 if wd == "科幻" else 400)
            o.append(f'<rect x="{bx + 36}" y="{y + 74}" width="{p * 1.2}" height="14" rx="3" fill="{RED if wd == "科幻" else "#b6c8ee"}"/>')
            T(o, bx + 36, y + 108, f"{p}%", 13, RED if wd == "科幻" else GRAY, 700 if wd == "科幻" else 400)
        T(o, L + 18, y + 136, "正确答案科幻排第一，但只拿到 45%，一半多分给了别的 token", 13, GRAY)
    elif i == 1:
        T(o, L + 18, y + 56, "正确答案只得了 45% → 损失 = −ln(0.45) ≈ 0.8", 14)
        T(o, L + 18, y + 78, "给正确答案的可能性越低，损失越大；全对时损失是 0", 13, GRAY)
    elif i == 2:
        T(o, L + 18, y + 56, "从损失往回，沿路把每一段的影响相乘，", 14)
        T(o, L + 18, y + 78, "一次算出每个参数的梯度。只算梯度，不改参数", 14)
    else:
        T(o, L + 18, y + 56, "每个参数：新值 = 旧值 − 学习率 × 梯度", 14, INK, 700)
        T(o, L + 18, y + 78, "改完之后，科幻的可能性会高一点，损失会低一点", 13, GRAY)
    y += h
    if i < 3:
        arrow(o, L + W / 2, y, L + W / 2, y + 20)
        y += 22
# 回环
o.append(f'<path d="M{L},{tops[3] + 46} H{L - 50} V{tops[0] + 40} H{L - 4}" fill="none" stroke="{GRAY}" stroke-width="2" stroke-dasharray="6 5" marker-end="url(#ag)"/>')
o.append(f'<text transform="translate({L - 62},{(tops[0] + tops[3]) / 2 + 40}) rotate(-90)" text-anchor="middle" font-size="13" fill="{GRAY}">换下一段资料，重复几百万次</text>')
y += 34
T(o, 320, y, "前向、损失、反向、修改，四步合起来才是训练的「一步」", 14, INK, 700, "middle")
save("04-training-step", y + 26, o)

# ========== 图 2：梯度下降 ==========
o = []
title(o, "梯度下降：蒙着眼睛下山", "包书皮：价钱 = 本数 × w，正确的 w 是 3")
X0, X1, Y0, Y1 = 80, 600, 430, 110        # w 0..6 → x；损失 0..35 → y
px = lambda w: X0 + w / 6 * (X1 - X0)
py = lambda l: Y0 - l / 35 * (Y0 - Y1)
loss = lambda w: 14 / 3 * (w - 3) ** 2
arrow(o, X0, Y0, X1 + 10, Y0)
arrow(o, X0, Y0, X0, Y1 - 20)
T(o, X1 + 10, Y0 + 40, "w →", 13, GRAY, 400, "end")
T(o, X0 + 8, Y1 - 22, "↑ 损失", 13, GRAY)
for w in range(0, 7):
    T(o, px(w), Y0 + 20, w, 12, GRAY, 400, "middle")
for l in (0, 10, 20, 30):
    T(o, X0 - 8, py(l) + 4, l, 12, GRAY, 400, "end")
pts = [(0.35 + i * 0.01) for i in range(0, 531)]
pts = [w for w in pts if loss(w) <= 35]
o.append('<polyline fill="none" stroke="#9aa6b2" stroke-width="2.5" points="' + " ".join(f"{px(w):.1f},{py(loss(w)):.1f}" for w in pts) + '"/>')
T(o, px(3), py(0) + 38, "谷底 w = 3，损失 0", 13, GREEN, 700, "middle")
# 切线：w=1 处坡度 −18.67
s = -56 / 3
o.append(f'<line x1="{px(0.55)}" y1="{py(loss(1) + s * -0.45)}" x2="{px(1.45)}" y2="{py(loss(1) + s * 0.45)}" stroke="{AMBER}" stroke-width="2.5"/>')
T(o, px(1.5), py(loss(1)) - 6, "w = 1 处的坡度：−18.7", 13, AMBER, 700)
T(o, px(1.5), py(loss(1)) + 12, "（负号：往右是下坡）", 12, AMBER)
# 学习率太大
arrow(o, px(1), py(loss(1)), px(5.67) - 4, py(loss(5.67)) + 4, RED, "ar", 2, "6 5")
T(o, px(4.1), py(loss(5.67)) - 26, "学习率 0.25：一步跨过谷底，", 13, RED, 700, "middle")
T(o, px(4.1), py(loss(5.67)) - 8, "落在对面更高的地方", 13, RED, 700, "middle")
o.append(f'<circle cx="{px(5.67)}" cy="{py(loss(5.67))}" r="6" fill="{RED}"/>')
# 学习率 0.05 的 6 步
ws = [1.0]
for _ in range(6):
    ws.append(ws[-1] - 0.05 * (28 / 3) * (ws[-1] - 3))
for a, b in zip(ws, ws[1:]):
    arrow(o, px(a), py(loss(a)), px(b) - 2, py(loss(b)) - 1, GREEN, "an", 2)
for w in ws:
    o.append(f'<circle cx="{px(w)}" cy="{py(loss(w))}" r="5.5" fill="{GREEN}"/>')
T(o, px(1) - 10, py(loss(1)) - 10, "起点 w = 1", 13, INK, 700, "end")
y = Y0 + 46
o.append(f'<rect x="40" y="{y}" width="560" height="150" rx="10" fill="#f6f8fa" stroke="{LINE}"/>')
T(o, 60, y + 30, "每一步：新的 w = 旧的 w − 学习率 × 梯度（学习率 0.05）", 15, INK, 700)
T(o, 60, y + 58, f'<tspan fill="{GREEN}" font-weight="700">w：1.00 → 1.93 → 2.43 → 2.70 → 2.84 → 2.91 → 2.95</tspan>', 14)
T(o, 60, y + 84, "损失：18.67 → 5.31 → 1.51 → 0.43 → 0.12 → 0.03", 14)
T(o, 60, y + 112, "越靠近谷底坡越平，梯度越小，步子自然越迈越小", 13, GRAY)
T(o, 60, y + 134, "我们从没告诉它答案是 3，它自己一步步走到了谷底", 13, GRAY)
save("04-gradient-descent", y + 172, o)

# ========== 图 3：反向传播 ==========
o = []
title(o, "反向传播：从损失往回，一路相乘", "两个参数的小例子：x = 2，w1 = 3，w2 = 4，正确答案 30")
NY, NW, NH = 230, 100, 56
nodes = [("x", "2", 70), ("h", "6", 240), ("输出", "24", 410), ("损失", "36", 570)]
for name, val, cx in nodes:
    hl = name == "h"
    o.append(f'<rect x="{cx - NW / 2}" y="{NY - NH / 2}" width="{NW}" height="{NH}" rx="8" fill="{"#fff6e5" if hl else "#ffffff"}" stroke="{AMBER if hl else INK}" stroke-width="{2.5 if hl else 1.5}"/>')
    T(o, cx, NY - 4, name, 13, GRAY, 400, "middle")
    T(o, cx, NY + 18, val, 20, INK, 700, "middle")
T(o, 240, NY + 48, "前向时存下来，反向要用", 12, AMBER, 700, "middle")
# 参数
for name, val, cx in [("w1", "3", 155), ("w2", "4", 325)]:
    o.append(f'<circle cx="{cx}" cy="140" r="26" fill="#eaf1fd" stroke="{BLUE}" stroke-width="2"/>')
    T(o, cx, 136, name, 13, GRAY, 400, "middle")
    T(o, cx, 156, val, 17, INK, 700, "middle")
    arrow(o, cx, 166, cx, NY - 8, BLUE, "ab", 1.5)
# 前向箭头
for (a, b, lab) in [(70, 240, "× w1"), (240, 410, "× w2"), (410, 570, "(·−30)²")]:
    arrow(o, a + NW / 2, NY, b - NW / 2 - 2, NY, BLUE, "ab", 2.5)
T(o, 34, 104, "① 往前算（蓝）", 15, BLUE, 700)
# 反向
BY = 360
T(o, 34, BY - 50, "② 往回算（橙）：每到一处，乘上这一段的影响", 15, AMBER, 700)
rb = [(570, "损失", "从这里出发", ""), (410, "输出的梯度", "−12", "= 2 × (24 − 30)"), (240, "h 的梯度", "−48", "= −12 × w2(4)")]
for cx, label, val, note in rb:
    o.append(f'<rect x="{cx - 58}" y="{BY - 22}" width="116" height="50" rx="8" fill="#fff6e5" stroke="{AMBER}" stroke-width="1.5"/>')
    T(o, cx, BY - 2, label, 12, GRAY, 400, "middle")
    T(o, cx, BY + 18, val, 15, AMBER, 700, "middle")
    if note:
        T(o, cx, BY + 46, note, 12, AMBER, 400, "middle")
arrow(o, 510, BY + 3, 472, BY + 3, AMBER, "aa", 2.5)
arrow(o, 350, BY + 3, 302, BY + 3, AMBER, "aa", 2.5)
# 参数的梯度
o.append(f'<rect x="40" y="{BY + 76}" width="560" height="96" rx="10" fill="#fff6e5" stroke="{AMBER}"/>')
T(o, 60, BY + 104, "路过谁，就顺手算出谁的梯度：", 14, INK, 700)
T(o, 60, BY + 132, f'w2 的梯度 = 输出的梯度(−12) × <tspan fill="{AMBER}" font-weight="700">h(6)</tspan> = <tspan font-weight="700">−72</tspan>', 14)
T(o, 60, BY + 158, "w1 的梯度 = h 的梯度(−48) × x(2) = <tspan font-weight=\"700\">−96</tspan>", 14)
y = BY + 196
T(o, 320, y, "两个梯度都是负数：输出偏小了，w1、w2 都该往大调", 13, GRAY, 400, "middle")
T(o, 320, y + 22, "w2 的梯度要用到 h = 6，这就是前向传播必须把中间结果存下来的原因", 13, INK, 700, "middle")
save("04-backprop", y + 46, o)
print("ok")
