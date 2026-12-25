"""生成 12 篇的图：python3 assets/gen12.py

GRPO 的例子是书店算账题。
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


def tag(o, x, y, s, col):
    w = 14 + len(s) * 13
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="22" rx="11" fill="{col}"/>')
    T(o, x + w / 2, y + 15.5, s, 12, "#ffffff", 700, "middle")
    return w


# ========== 图 1：三种方法，各省掉了什么 ==========
o = []
title(o, "三种方法，各省掉了什么", "训练时要同时开着的模型")
MODELS = [("训练中的模型", BLUE, "#eaf1fd"), ("参考模型", GRAY, "#f2f4f6"), ("奖励模型", AMBER, "#fff6e5"), ("价值模型", PURPLE, "#f1ecfb")]
X, CW, GAP = 150, 106, 6
for j, (m, c, _) in enumerate(MODELS):
    T(o, X + j * (CW + GAP) + CW / 2, 108, m, 12.5, c, 700, "middle")
rows = [
    ("PPO", "10 篇", "开 4 个", [("改参数", 0), ("不改", 0), ("不改", 0), ("改参数", 0)]),
    ("DPO", "11 篇", "开 2 个", [("改参数", 0), ("不改", 0), ("倍数当分数", 1), ("不需要", 1)]),
    ("GRPO", "本篇", "开 2～3 个", [("改参数", 0), ("不改", 0), ("可换成程序", 2), ("组内平均分", 1)]),
]
y = 122
for name, sub, cnt, cells in rows:
    T(o, 40, y + 28, name, 18, INK, 700)
    T(o, 40, y + 50, cnt, 12.5, GRAY)
    T(o, 40 + len(name) * 12 + 6, y + 28, sub, 12, MUTED)
    for j, (note, kind) in enumerate(cells):
        m, c, bg = MODELS[j]
        x = X + j * (CW + GAP)
        if kind == 0:
            box(o, x, y + 8, CW, 50, bg, c, 1.6)
            T(o, x + CW / 2, y + 38, note, 13, c, 700, "middle")
        elif kind == 1:
            box(o, x, y + 8, CW, 50, "#ffffff", "#c4cad1", 1.2, dash=True)
            T(o, x + CW / 2, y + 30, "省掉", 12, MUTED, 400, "middle")
            T(o, x + CW / 2, y + 48, note, 12.5, GREEN, 700, "middle")
        else:
            box(o, x, y + 8, CW, 50, "#fffaf0", AMBER, 1.2, dash=True)
            T(o, x + CW / 2, y + 30, "看情况", 12, MUTED, 400, "middle")
            T(o, x + CW / 2, y + 48, note, 12.5, AMBER, 700, "middle")
    y += 72
y += 14
box(o, 40, y, 560, 80)
T(o, 56, y + 30, "• DPO：直接拿「A 比 B 好」的数据训练，训练时不用自己写回答", 13.5)
T(o, 56, y + 58, "• GRPO：同一道题写一组回答，和这组的平均分比；能核对答案的题用程序判分", 13.5)
save("12-three-methods", y + 102, o)

# ========== 图 2：GRPO 算一遍 ==========
o = []
title(o, "GRPO：同一道题写一组，和组内平均比", "题目：3 本《三体》（23 元一本）加 1 本 32 元的《球状闪电》，一共多少元？（101）")
y = 100
heads = [(52, "回答", "start"), (100, "解题过程（模型自己写的）", "start"), (390, "答案", "middle"), (446, "得分", "middle"),
         (500, "优势", "middle"), (596, "怎么改", "end")]
for x, h, a in heads:
    T(o, x, y + 12, h, 12, MUTED, 400, a)
y += 22
rows = [("3 × 23 = 69，69 + 32 = 101", 101, 1), ("3 × 23 = 66，66 + 32 = 98", 98, 0),
        ("先算 23 + 32 = 55，再加两本 46，得 101", 101, 1), ("4 本都按 23 算：4 × 23 = 92", 92, 0)]
for i, (p, a, s) in enumerate(rows):
    yy = y + i * 34
    adv = 1 if s else -1
    col = GREEN if s else RED
    box(o, 40, yy, 560, 28, "#e8f5ec" if s else "#fbeceb", "none", 0, 6)
    T(o, 52, yy + 19, f"{i + 1}", 13, INK, 700)
    T(o, 100, yy + 19, p, 13, INK)
    T(o, 390, yy + 19, f"{a} {'✓' if s else '✗'}", 13, col, 700, "middle")
    T(o, 446, yy + 19, s, 13, INK, 700, "middle")
    T(o, 500, yy + 19, f"{adv:+d}", 13, col, 700, "middle")
    T(o, 596, yy + 19, "整段调高" if s else "整段调低", 12.5, col, 700, "end")
y += 4 * 34 + 10
T(o, 52, y + 14, "组平均 = (1 + 0 + 1 + 0) ÷ 4 = 0.5　　组标准差 = 0.5", 13.5, INK, 700)
T(o, 52, y + 38, "优势 = (得分 − 组平均) ÷ 组标准差　→　(1 − 0.5) ÷ 0.5 = +1", 13.5, INK, 700)
y += 58
for i, (h, lines, col, bg) in enumerate([
        ("PPO 怎么办", ["每题只写 1 个回答，没法求平均", "另请一个价值模型，估计", "「这道题一般能拿几分」"], PURPLE, "#f1ecfb"),
        ("全对或全错时", ["全对：1、1、1、1，优势全是 0", "全错：0、0、0、0，优势也全是 0", "分不出好坏，这道题白练"], AMBER, "#fff6e5")]):
    x = 40 + i * 290
    box(o, x, y, 270, 112, bg, col, 1.5)
    T(o, x + 16, y + 26, h, 14, col, 700)
    for j, ln in enumerate(lines):
        T(o, x + 16, y + 52 + j * 22, ln, 12.5, INK)
y += 126
box(o, 40, y, 560, 54)
T(o, 320, y + 33, "判分程序只看最后的答案，从没人教过它解题过程该怎么写", 14, INK, 700, "middle")
save("12-grpo", y + 76, o)

# ========== 图 3：DeepSeek-R1 怎么练出来的 ==========
o = []
title(o, "DeepSeek-R1 是怎么练出来的", "先做了一个大胆的实验 R1-Zero，再分四个阶段练出正式版")
y = 98
box(o, 40, y, 560, 112, "#f6f8fa", LINE, 1.2)
T(o, 56, y + 26, "R1-Zero：跳过 SFT，一条示范都不给", 15, INK, 700)
x = 56
for t, col, bg in [("DeepSeek-V3 基座", GRAY, "#ffffff"), ("GRPO + 程序判分", GREEN, "#e8f5ec")]:
    box(o, x, y + 42, 150, 34, bg, col, 1.5, 8)
    T(o, x + 75, y + 64, t, 13, col, 700, "middle")
    x += 150
    arrow(o, x + 4, y + 59, x + 26, y + 59)
    x += 30
T(o, x + 2, y + 56, "会推理了，回答越写越长", 12.5, INK, 700)
T(o, x + 2, y + 74, "但中英混杂、格式乱、难读", 12.5, RED)
T(o, 56, y + 100, "AIME 2024 数学竞赛题，正确率 15.6% → 71.0%", 12.5, GRAY)
y += 130
T(o, 40, y + 14, "正式版 DeepSeek-R1：四个阶段", 15, INK, 700)
y += 26
stages = [("① 冷启动", "SFT", BLUE, "#eaf1fd", ["先用几千条写得规整的长推理示范，", "教它「好读的推理长什么样」"]),
          ("② 练推理", "GRPO", GREEN, "#e8f5ec", ["和 R1-Zero 一样用程序判分，", "再加一条「语言要一致」的奖励，治中英混杂"]),
          ("③ 再做一轮 SFT", "SFT", BLUE, "#eaf1fd", ["让 ② 的模型大量做题，只留答对、写得好的约 60 万条，", "再加约 20 万条写作、问答等普通数据"]),
          ("④ 全面打磨", "GRPO", GREEN, "#e8f5ec", ["推理题继续用程序判分，", "日常对话用奖励模型打分"])]
for i, (h, kind, col, bg, lines) in enumerate(stages):
    box(o, 40, y, 560, 76, bg, col, 1.5)
    T(o, 56, y + 26, h, 14.5, INK, 700)
    tag(o, 600 - 16 - (14 + len(kind) * 13), y + 10, kind, col)
    for j, ln in enumerate(lines):
        T(o, 56, y + 50 + j * 19, ln, 12.5, INK)
    y += 76
    if i < 3:
        arrow(o, 320, y + 2, 320, y + 16)
        y += 20
y += 12
T(o, 40, y + 14, "③ 的约 80 万条数据，还拿去给 Qwen、Llama 的小模型做 SFT，得到 1.5B～70B 的蒸馏版", 12.5, GRAY)
save("12-r1-pipeline", y + 36, o)
