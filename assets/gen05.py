"""生成 05 篇的三张图：python3 assets/gen05.py

图 1、图 3 的百分比来自 code/05-attention/attention_real.py 的真实输出
（Qwen2.5-0.5B-Instruct 第 15 层第 14 个头）；图 2 的数字和 attention.py 的输出一致。
"""
import subprocess

from figlib import CHROME, FONT as F, HERE

BLUE, AMBER, GREEN, RED, INK, GRAY, LINE = "#3b6fd8", "#c97a12", "#2a8a3e", "#cf4a42", "#1f2328", "#57606a", "#d0d7de"
# 图 1 的弧线箭头要固定大小（markerUnits=userSpaceOnUse），不随线宽缩放，所以这组图自带 marker 定义
DEFS = "<defs>" + "".join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
    for k, c in [("ag", GRAY), ("ab", BLUE), ("aa", AMBER)]) + f'<marker id="af" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>' + "</defs>"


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


def arrow(o, x1, y1, x2, y2, color=GRAY, mk="ag", w=2):
    o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}" marker-end="url(#{mk})"/>')


def box(o, x, y, w, h, fill="#f6f8fa", stroke=LINE, sw=1, rx=10):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


# ========== 图 1：全景 ==========
o = []
title(o, "注意力：「这样的」回头看一遍前面的话", "Qwen2.5-0.5B 第 15 层第 14 个头的真实数字")
toks = ["有没有", "像", "《", "三", "体", "》", "这样的"]
pct = {"有没有": 18, "像": 1, "《": 2, "三": 5, "体": 57, "》": 17}
ws = [18 * len(t) + 30 for t in toks]
gap = 10
x = (640 - sum(ws) - gap * (len(toks) - 1)) / 2
TY = 250
xs = []
for t, w in zip(toks, ws):
    hl = t == "这样的"
    strong = pct.get(t, 0) >= 15
    box(o, x, TY, w, 40, "#fff6e5" if hl else "#ffffff", AMBER if hl else INK, 2 if hl else 1.2, 8)
    T(o, x + w / 2, TY + 26, t, 16, INK, 700 if hl or strong else 400, "middle")
    xs.append(x + w / 2)
    x += w + gap
sx = xs[-1]
for t, cx in zip(toks[:-1], xs[:-1]):
    p = pct[t]
    strong = p >= 15
    h = min(46 + (sx - cx) * 0.34, 170)
    col = BLUE if strong else "#b6c8ee"
    o.append(f'<path d="M{sx},{TY} C{sx},{TY - h} {cx},{TY - h} {cx},{TY - 6}" fill="none" stroke="{col}" stroke-width="{1 + p / 8:.1f}" marker-end="url(#af)"/>')
    T(o, cx, TY + 62, f"{p}%", 15 if strong else 13, BLUE if strong else GRAY, 700 if strong else 400, "middle")
T(o, 320, 102, "「这样的」把注意力分给前面的 token（看自己的 1% 没有画）", 13, GRAY, 400, "middle")
y = TY + 92
box(o, 40, y, 260, 92)
T(o, 56, y + 28, "注意力之前", 14, INK, 700)
T(o, 56, y + 54, "「这样的」= 查表取出的那一行", 13)
T(o, 56, y + 76, "不管前面是哪本书，都一模一样", 13, GRAY)
arrow(o, 306, y + 46, 334, y + 46, GRAY, "ag", 2.5)
box(o, 340, y, 260, 92, "#eaf1fd", BLUE, 1.5)
T(o, 356, y + 28, "注意力之后", 14, INK, 700)
T(o, 356, y + 54, "「这样的」的向量里混进了《三体》", 13)
T(o, 356, y + 76, "后面的层就知道要找哪一类书", 13, GRAY)
save("05-attention-overview", y + 116, o)

# ========== 图 2：计算四步 ==========
o = []
title(o, "注意力的计算：以「它」为例", "店员 → 《三体》→ 它，向量 = [像东西的程度, 像人的程度]")
L, W = 40, 560
y = 92
steps = []


def stage(y, h, label, color, bg):
    box(o, L, y, W, h, bg, color, 1.8)
    T(o, L + 16, y + 26, label, 15, color, 700)


# 第 0 步
stage(y, 112, "第 0 步：输入", GRAY, "#f6f8fa")
T(o, L + 16, y + 54, "词的向量：店员 [0, 1]　三体 [1, 0]　它 [0.5, 0.5]", 14)
T(o, L + 16, y + 80, "Q 参数表 [1, 0] / [1, 0]　K 参数表 [2, 0] / [0, 2]　V 参数表 [1, 0] / [0, 1]", 13)
T(o, L + 16, y + 100, "（参数表 = 训练出来的规则；向量 × 表 = 第 1 个数 × 第 1 行 + 第 2 个数 × 第 2 行）", 12, GRAY)
y += 112
arrow(o, 320, y, 320, y + 20)
y += 22
# 第 1 步
stage(y, 106, "第 1 步：向量 × 参数表，得到 Q、K、V", BLUE, "#eaf1fd")
rows = [("它", "Q [1, 0]", "K [1, 1]", "V [0.5, 0.5]"), ("三体", "", "K [2, 0]", "V [1, 0]"), ("店员", "", "K [0, 2]", "V [0, 1]")]
for i, (w_, q, k, v) in enumerate(rows):
    yy = y + 50 + i * 20
    T(o, L + 16, yy, w_, 13, INK, 700)
    T(o, L + 80, yy, q, 13, BLUE, 700)
    T(o, L + 200, yy, k, 13)
    T(o, L + 320, yy, v, 13)
T(o, L + 430, y + 70, "「它」的 Q：", 12, GRAY)
T(o, L + 430, y + 88, "在找像东西的词", 12, GRAY)
y += 106
arrow(o, 320, y, 320, y + 20)
y += 22
# 第 2 步
stage(y, 100, "第 2 步：打分，「它」的 Q 和每个词的 K 做点积", AMBER, "#fff6e5")
for i, (w_, calc, s) in enumerate([("店员", "1×0 + 0×2", "0"), ("三体", "1×2 + 0×0", "2"), ("它", "1×1 + 0×1", "1")]):
    cx = L + 16 + i * 180
    T(o, cx, y + 58, f"{w_}：{calc}", 13)
    T(o, cx, y + 82, f"= {s}", 15, AMBER, 700)
y += 100
arrow(o, 320, y, 320, y + 20)
y += 22
# 第 3 步
stage(y, 118, "第 3 步：softmax，把分数换成百分比", GREEN, "#e8f5ec")
for i, (w_, p) in enumerate([("店员", 9), ("三体", 67), ("它", 24)]):
    yy = y + 48 + i * 22
    T(o, L + 56, yy + 13, w_, 14, INK, 700 if w_ == "三体" else 400, "end")
    o.append(f'<rect x="{L + 66}" y="{yy}" width="{p * 4}" height="16" rx="3" fill="{GREEN if w_ == "三体" else "#a9d5b4"}"/>')
    T(o, L + 74 + p * 4, yy + 13, f"{p}%", 13, GREEN if w_ == "三体" else INK, 700 if w_ == "三体" else 400)
T(o, L + 400, y + 64, "先取 e 的次方，", 12, GRAY)
T(o, L + 400, y + 82, "再按比例分，", 12, GRAY)
T(o, L + 400, y + 100, "差距会被拉大", 12, GRAY)
y += 118
arrow(o, 320, y, 320, y + 20)
y += 22
# 第 4 步
stage(y, 106, "第 4 步：按百分比混合每个词的 V", RED, "#fdeceb")
T(o, L + 16, y + 56, "9% × [0, 1] + 67% × [1, 0] + 24% × [0.5, 0.5] = [0.79, 0.21]", 14)
T(o, L + 16, y + 84, f'「它」：[0.5, 0.5] → <tspan fill="{RED}" font-weight="700">[0.79, 0.21]</tspan>，明显偏向「东西」，后面猜「书架」就更准', 13)
y += 106
save("05-attention-steps", y + 28, o)

# ========== 图 3：因果遮罩（真实的一个头）==========
o = []
title(o, "只能看自己和前面的 token", "Qwen2.5-0.5B 第 15 层第 14 个头，每一行是一个 token 在做注意力")
toks = ["有没有", "像", "《", "三", "体", "》", "这样的", "科幻", "小说", "？"]
M = [[100], [97, 3], [96, 1, 3], [83, 2, 3, 12], [46, 0, 1, 5, 47], [31, 1, 3, 5, 37, 23],
     [18, 1, 2, 5, 57, 17, 1], [15, 0, 1, 2, 52, 5, 0, 25], [26, 1, 2, 3, 19, 11, 1, 19, 19],
     [49, 3, 3, 4, 7, 13, 3, 5, 8, 4]]
C, GX, GY = 46, 120, 150
T(o, GX + C * 5, GY - 40, "被看的 token", 13, GRAY, 400, "middle")
for j, t in enumerate(toks):
    T(o, GX + C * j + C / 2, GY - 10, t, 12 if len(t) > 2 else 13, INK, 700, "middle")
for i, t in enumerate(toks):
    hl = t == "这样的"
    T(o, GX - 10, GY + C * i + C / 2 + 5, t, 13, AMBER if hl else INK, 700, "end")
    for j in range(len(toks)):
        x0, y0 = GX + C * j, GY + C * i
        if j > i:
            o.append(f'<rect x="{x0}" y="{y0}" width="{C}" height="{C}" fill="#eceff2" stroke="#ffffff" stroke-width="2"/>')
        else:
            v = M[i][j]
            a = 0.06 + 0.86 * v / 100
            o.append(f'<rect x="{x0}" y="{y0}" width="{C}" height="{C}" fill="{BLUE}" fill-opacity="{a:.2f}" stroke="#ffffff" stroke-width="2"/>')
            T(o, x0 + C / 2, y0 + C / 2 + 4, f"{v}%", 11, "#ffffff" if v > 45 else INK, 700 if v > 45 else 400, "middle")
r = toks.index("这样的")
o.append(f'<rect x="{GX - 2}" y="{GY + C * r - 2}" width="{C * (r + 1) + 4}" height="{C + 4}" rx="4" fill="none" stroke="{AMBER}" stroke-width="2.5"/>')
T(o, GX + C * 7.2, GY + C * 1.4, "灰色：排在后面的 token，看不到", 13, GRAY, 400, "middle")
y = GY + C * 10 + 28
box(o, 40, y, 560, 92)
T(o, 56, y + 30, "• 橙框那一行：「这样的」主要在看「体」（57%）", 14)
T(o, 56, y + 56, "• 右上角全是灰的：每个 token 都只能看自己和前面的 token", 14)
T(o, 56, y + 80, "• 第一个 token「有没有」前面什么都没有，只能 100% 看自己", 13, GRAY)
save("05-causal-mask", y + 116, o)
print("ok")
