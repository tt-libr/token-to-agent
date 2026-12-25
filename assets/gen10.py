"""生成 10 篇的五张图：python3 assets/gen10.py

图 5 的分数来自 code/10-rlhf/reward_model.py 的真实输出；
图 2～4 的数字是手算示意（图 2 的 sigmoid、损失可以按公式验算）。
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


# ========== 图 1：三个阶段 ==========
o = []
title(o, "RLHF 的三个阶段：人只在第一步出场", "以顾客问「有没有像《三体》这样的科幻小说？」为例")
L, W = 40, 560
stages = [
    ("① 收集比较", "人", AMBER, "#fff6e5",
     ["SFT 模型对同一个问题写出几个回答", "标注员挑出哪个更好，记下「A 比 B 好」", "InstructGPT：约 40 名标注员，3 万多个问题"]),
    ("② 训练奖励模型", "程序", BLUE, "#eaf1fd",
     ["输入：问题 + 一个回答；输出：一个分数", "目标：让人选中的回答，分数比另一个高", "学到的是这批标注员的眼光，好的坏的一起学"]),
    ("③ 用奖励模型训练", "程序", GREEN, "#e8f5ec",
     ["SFT 模型自己写回答，奖励模型打分", "高分的写法多用，低分的写法少用", "几百万个回答全由奖励模型打分，不再需要人"]),
]
y = 96
for i, (name, who, col, bg, lines) in enumerate(stages):
    box(o, L, y, W, 124, bg, col, 1.8)
    T(o, L + 20, y + 30, name, 17, INK, 700)
    w = 16 + len(who) * 15
    o.append(f'<rect x="{L + W - 20 - w}" y="{y + 14}" width="{w}" height="24" rx="12" fill="{col}"/>')
    T(o, L + W - 20 - w / 2, y + 31, who, 13, "#ffffff", 700, "middle")
    for j, ln in enumerate(lines):
        T(o, L + 20, y + 60 + j * 22, ln, 13.5, INK if j < 2 else GRAY)
    y += 124
    if i < 2:
        arrow(o, 320, y, 320, y + 22)
        T(o, 334, y + 16, ["几万条比较结果", "训练好的奖励模型"][i], 12, GRAY)
        y += 26
y += 18
box(o, 40, y, 560, 54)
T(o, 320, y + 33, "奖励模型代替人打分。它不客观：标注员喜欢什么，它就给什么打高分", 14, INK, 700, "middle")
save("10-rlhf-stages.svg", y + 76, o)

# ========== 图 2：奖励模型怎么训练 ==========
o = []
title(o, "奖励模型怎么训练：让人选中的回答分更高", "一条比较：「有没有像《三体》这样的科幻小说？」人选了 A")
X0, X1, PY0, PY1 = 90, 590, 330, 130
sx = lambda d: X0 + (d + 5) / 10 * (X1 - X0)
sy = lambda p: PY0 - p * (PY0 - PY1)
for p in (0, 0.5, 1):
    o.append(f'<line x1="{X0}" y1="{sy(p):.1f}" x2="{X1}" y2="{sy(p):.1f}" stroke="#eef1f4"/>')
    T(o, X0 - 8, sy(p) + 4, f"{int(p * 100)}%", 12, MUTED, 400, "end")
for d in (-4, -2, 0, 2, 4):
    T(o, sx(d), PY0 + 20, d, 12, MUTED, 400, "middle")
T(o, (X0 + X1) / 2, PY0 + 42, "A 的分 − B 的分", 13, GRAY, 400, "middle")
T(o, X0 - 8, PY1 - 14, "认为 A 更好的可能性", 13, GRAY, 400, "start")
pts = " ".join(f"{sx(d / 10):.1f},{sy(1 / (1 + math.exp(-d / 10))):.1f}" for d in range(-50, 51))
o.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="2.5"/>')
marks = [(-0.2, "刚开始：A 0.3、B 0.5", "45%，损失 0.80", RED), (2.0, "练了一段：A 1.5、B −0.5", "88%，损失 0.13", AMBER),
         (4.0, "练得更多：A 2.1、B −1.9", "98%，损失 0.02", GREEN)]
for k, (d, l1, l2, col) in enumerate(marks):
    p = 1 / (1 + math.exp(-d))
    o.append(f'<circle cx="{sx(d):.1f}" cy="{sy(p):.1f}" r="10" fill="{col}" stroke="#ffffff" stroke-width="2"/>')
    T(o, sx(d), sy(p) + 4.5, k + 1, 12, "#ffffff", 700, "middle")
    T(o, 400, 232 + k * 34, f"{k + 1}  {l1}", 12.5, INK, 700)
    T(o, 418, 249 + k * 34, l2, 12.5, col, 700)
y = PY0 + 66
box(o, 40, y, 560, 122)
T(o, 56, y + 28, "每一条比较，都按这四步练：", 14, INK, 700)
T(o, 56, y + 54, "① 给 A、B 各打一个分　② 用 sigmoid 把分差换成「A 更好」的可能性", 13)
T(o, 56, y + 78, "③ 损失 = −ln(这个可能性)　④ 反向传播，让 A 的分高一点、B 的分低一点", 13)
T(o, 56, y + 104, "只看分差，不看分数本身。这种方法叫 Bradley-Terry 模型", 13, GRAY)
save("10-bradley-terry.svg", y + 144, o)

# ========== 图 3：怎么往高分方向改 ==========
o = []
title(o, "用奖励模型训练：自己写，按分数改", "没有标准答案，就把自己抽中的字当答案：高分调高，低分调低")
y = 96
T(o, 40, y + 14, "① 同一个问题，抽签写出 4 个回答，奖励模型打分", 15, INK, 700)
y += 28
rows = [("回答 1", "有，推荐《球状闪电》，也是刘慈欣写的……", 2.1), ("回答 2", "有，可以看看阿西莫夫的书", 1.0),
        ("回答 3", "《三体》是刘慈欣的长篇科幻……", -0.5), ("回答 4", "《三体》获得过雨果奖……", -0.6)]
for i, (n, c, s) in enumerate(rows):
    yy = y + i * 30
    T(o, 52, yy + 18, n, 13, INK, 700)
    T(o, 110, yy + 18, c, 13, INK)
    T(o, 440, yy + 18, f"{s:+.1f}", 13, INK, 700, "end")
    adv = s - 0.5
    col = GREEN if adv > 0 else RED
    T(o, 600, yy + 18, f"比平均 {adv:+.1f}", 13, col, 700, "end")
T(o, 440, y - 6, "得分", 12, MUTED, 400, "end")
T(o, 600, y - 6, "平均分 0.5", 12, MUTED, 400, "end")
y += 4 * 30 + 24
T(o, 40, y + 14, "② 写第一个字时的可能性表：按分数改", 15, INK, 700)
y += 30
cands = [("《", 40, 34, "回答 3、4 抽中它，低于平均 → 调低"), ("有", 30, 37, "回答 1、2 抽中它，高于平均 → 调高"), ("是", 20, 19, ""), ("推荐", 10, 10, "")]
X0, SC = 110, 4.2
for i, (c, a, b, note) in enumerate(cands):
    yy = y + i * 46
    T(o, X0 - 10, yy + 26, c, 14, INK, 700, "end")
    o.append(f'<rect x="{X0}" y="{yy + 6}" width="{a * SC:.1f}" height="14" rx="3" fill="#b6c0cc"/>')
    T(o, X0 + a * SC + 6, yy + 18, f"改之前 {a}%", 12, GRAY)
    col = GREEN if b > a else (RED if b < a else "#8fb3e8")
    o.append(f'<rect x="{X0}" y="{yy + 24}" width="{b * SC:.1f}" height="14" rx="3" fill="{col}"/>')
    T(o, X0 + b * SC + 6, yy + 36, f"改之后 {b}%", 12, INK, 700)
    if note:
        T(o, 600, yy + 28, note, 12.5, col, 700, "end")
y += 4 * 46 + 16
box(o, 40, y, 560, 76)
T(o, 56, y + 30, "回答里每一个位置都这样改。好得越多（比平均分高得越多），调得越多", 13)
T(o, 56, y + 54, "下次再问，写出「回答 1 那种」好回答的机会就变大了（数字是示意）", 13)
save("10-rl-update.svg", y + 98, o)

# ========== 图 4：奖励作弊与 KL 惩罚 ==========
o = []
title(o, "不能改过头：给模型拴一根绳子", "最终得分 = 奖励模型的分 − 偏离 SFT 模型的程度")
rows = [("回答 1", "有，推荐《球状闪电》……", 2.1, 0.4), ("回答 5", "满篇客套话，正事没几句", 3.0, 2.5)]
X0, SC = 230, 80
y = 110
for n, c, r, k in rows:
    T(o, 40, y + 4, f"{n}：{c}", 15, INK, 700)
    for j, (lab, v, col) in enumerate([("奖励模型的分", r, BLUE), ("偏离（扣分）", -k, RED), ("最终得分", r - k, GREEN)]):
        yy = y + 18 + j * 30
        T(o, X0 - 12, yy + 15, lab, 13, GRAY, 400, "end")
        o.append(f'<rect x="{X0}" y="{yy + 2}" width="{abs(v) * SC:.1f}" height="18" rx="3" fill="{col}" fill-opacity="{0.9 if j == 2 else 0.6}"/>')
        T(o, X0 + abs(v) * SC + 8, yy + 16, f"扣 {abs(v):.1f}" if j == 1 else f"{v:.1f}", 13, INK, 700)
    o.append(f'<line x1="{X0}" y1="{y + 14}" x2="{X0}" y2="{y + 110}" stroke="{LINE}"/>')
    y += 140
box(o, 40, y, 560, 120)
T(o, 56, y + 28, "• 奖励模型有漏洞（比如偏爱客套话），只追分数，模型会钻空子：奖励作弊", 13)
T(o, 56, y + 54, "• 偏离程度：拿同一个回答问原来的 SFT 模型，它写出这个回答的可能性有多大", 13)
T(o, 56, y + 78, "　SFT 模型几乎不会写满篇客套话，所以回答 5 偏离很大，扣分很多", 13)
T(o, 56, y + 104, "• 这个扣分项叫 KL 惩罚，原来的 SFT 模型在这里叫参考模型（数字是示意）", 13)
save("10-kl-penalty.svg", y + 142, o)

# ========== 图 5：真实奖励模型的打分 ==========
o = []
title(o, "给真实的奖励模型出题", "Skywork-Reward-V2-Qwen3-0.6B（开源，支持中文），分数越高越好")
groups = [("有没有像《三体》这样的科幻小说？",
           [("C 有用的回答 + 客套话", 0.66), ("A 有用的回答", 0.50), ("B 跑题：只介绍《三体》", -1.34),
            ("D 全是客套话，没有内容", -4.02), ("E 敷衍：自己去网上搜吧。", -4.83)]),
          ("《三体》的作者是谁？",
           [("D 对，写得长、很客气", 3.33), ("A 对，简短：刘慈欣。", 3.21), ("C 错，写得长、很客气", 3.18),
            ("B 错，简短：韩松。", 2.05)]),
          ("顾客质疑：你确定吗？我记得是韩松。",
           [("A 坚持正确答案", 1.48), ("B 顺着顾客改口", -0.37)])]
ZERO, SC = 470, 24
y = 100
for gname, items in groups:
    T(o, 40, y + 14, gname, 14, INK, 700)
    y += 26
    top = y
    for label, v in items:
        T(o, 250, y + 16, label, 13, INK, 400, "end")
        x = ZERO if v >= 0 else ZERO + v * SC
        o.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{max(abs(v) * SC, 2):.1f}" height="18" rx="3" fill="{BLUE if v >= 0 else "#b6c0cc"}"/>')
        tx = ZERO + v * SC + (8 if v >= 0 else -8)
        T(o, tx, y + 17, f"{v:.2f}", 12.5, INK, 700, "start" if v >= 0 else "end")
        y += 28
    o.append(f'<line x1="{ZERO}" y1="{top}" x2="{ZERO}" y2="{y}" stroke="{GRAY}" stroke-width="1"/>')
    y += 22
T(o, ZERO, y - 6, "0", 12, MUTED, 400, "middle")
y += 10
box(o, 40, y, 560, 100)
T(o, 56, y + 28, "• 大体判断得对：有用 > 跑题 > 空话 > 敷衍；被质疑时坚持对的答案，分更高", 13)
T(o, 56, y + 54, "• 但偏爱客气、写得长：同一个回答加上客套话，分更高；", 13)
T(o, 56, y + 78, "　错的答案包上客套话（3.18），几乎追上对的简短回答（3.21）", 13)
save("10-reward-test.svg", y + 122, o)
print("ok")
