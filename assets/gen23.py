"""生成 23 篇的三张图：python3 assets/gen23.py

例子都是街角书店；
23-result 的数字来自 23 篇 compare.py 的真实输出。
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


def step(o, x, y, w, s, model=True, h=34):
    """紫色 = 模型在干活，白色 = 程序"""
    box(o, x, y, w, h, TINT[PURPLE] if model else "#ffffff", PURPLE if model else LINE, 1.4 if model else 1.2, 8)
    T(o, x + w / 2, y + h / 2 + 5, s, 13, PURPLE if model else INK, 700 if model else 400, "middle")


# ========== 图 1：五种工作流模式 ==========
o = [EXTRA]
title(o, "五种工作流模式", "紫色是模型在干活，白色是程序；整体路线都是程序事先写好的")
PH, GAP = 112, 10
panels = [
    ("① 串行", "Prompt chaining", "一步接一步，上一步的输出给下一步", "例：给会员写新书到店通知"),
    ("② 分流", "Routing", "先分类，再交给对应的流程；每个分支怎么走是写死的", "例：顾客的各种留言"),
    ("③ 并行", "Parallelization", "几件事同时做，或者同一件事做几次投票", "例：一句话问了库存、预订、积分"),
    ("④ 主管派活", "Orchestrator-workers", "看了情况再拆任务，分给下属，最后汇总", "例：我这半年买的书，哪些出了续集？"),
    ("⑤ 写完再审", "Evaluator-optimizer", "一个写，一个审，不通过就带着意见重写", "例：给投诉顾客的正式回复"),
]
y = 96
for i, (name, en, desc, ex) in enumerate(panels):
    box(o, 30, y, 580, PH, SOFT, LINE, 1, 12)
    T(o, 46, y + 26, name, 15.5, INK, 700)
    T(o, 46, y + 46, en, 11, MUTED)
    T(o, 196, y + 26, desc, 13, GRAY)
    T(o, 196, y + 46, ex, 12, MUTED)
    by = y + 62
    if i == 0:
        xs = [46, 186, 326, 466]
        for j, (s, m) in enumerate([("提取书的要点", True), ("程序核对书价", False), ("写初稿", True), ("改成店里的口吻", True)]):
            step(o, xs[j], by, 118, s, m)
            if j < 3:
                line(o, [(xs[j] + 120, by + 17), (xs[j + 1] - 3, by + 17)])
    elif i == 1:
        step(o, 46, by, 92, "分类")
        line(o, [(140, by + 17), (166, by + 17)])
        for j, s in enumerate(["查库存", "换书", "找书推荐", "闲聊"]):
            step(o, 170 + j * 108, by, 98, s, False)
    elif i == 2:
        step(o, 46, by, 74, "拆开", False)
        line(o, [(122, by + 17), (148, by + 17)])
        for j, s in enumerate(["查库存", "查预订", "查积分"]):
            step(o, 152 + j * 118, by, 108, s)
        line(o, [(498, by + 17), (520, by + 17)])
        step(o, 524, by, 76, "合并", False)
    elif i == 3:
        step(o, 46, by, 104, "主管拆任务")
        line(o, [(152, by + 17), (176, by + 17)])
        for j in range(3):
            step(o, 180 + j * 86, by, 76, f"下属 {j + 1}")
        T(o, 474, by + 22, "…几个？", 13, AMBER, 700, "middle")
        line(o, [(500, by + 17), (520, by + 17)])
        step(o, 524, by, 76, "汇总")
    else:
        by += 4
        step(o, 46, by, 100, "写一版")
        line(o, [(148, by + 17), (180, by + 17)])
        step(o, 184, by, 96, "审一遍")
        line(o, [(232, by), (232, by - 10), (96, by - 10), (96, by - 2)], RED, 1.6)
        T(o, 290, by - 4, "不通过，带意见重写", 11.5, RED, 700)
        line(o, [(282, by + 17), (334, by + 17)], GREEN)
        T(o, 308, by + 32, "通过", 11.5, GREEN, 700, "middle")
        step(o, 338, by, 130, "程序查补偿金额", False)
        line(o, [(470, by + 17), (496, by + 17)])
        step(o, 500, by, 100, "发给顾客", False)
    y += PH + GAP
box(o, 30, y, 580, 48, "#ffffff", INK, 1.4, 12)
T(o, 320, y + 30, "模型在里面做判断，不等于它是 Agent；关键看整体路线由谁定", 14, INK, 700, "middle")
save("23-patterns", y + 70, o)

# ========== 图 2：从最简单的开始 ==========
o = [EXTRA]
title(o, "从最简单的开始，确实不够才往下走", "越往下越灵活，也越贵、越慢、越难控")
rows = [
    ("一次调用（加上 RAG、工具）就能办好吗？", "例：《三体》还有几本", "一次调用", GREEN),
    ("步骤固定、能事先写清楚吗？", "例：换书申请", "串行", BLUE),
    ("问题分几大类，每类办法不同吗？", "例：顾客的各种留言", "分流", BLUE),
    ("有几件互不相干的事，或想多一层保险吗？", "例：一句话问了库存、预订、积分", "并行", BLUE),
    ("有清楚的评判标准，改一改会更好吗？", "例：给投诉顾客的正式回复", "写完再审", BLUE),
    ("要拆子任务，但拆几个事先不知道吗？", "例：这半年买的书，哪些出了续集", "主管派活", AMBER),
    ("每一步都要看了结果才能定下一步吗？", "例：顾客的要求五花八门，列不全", "Agent", RED),
]
y = 100
for k, (q, ex, ans, col) in enumerate(rows):
    box(o, 40, y, 420, 50, "#ffffff", LINE, 1.2, 10)
    T(o, 56, y + 22, f"{k + 1}. {q}", 13.5, INK)
    T(o, 72, y + 41, ex, 11.5, MUTED)
    line(o, [(462, y + 25), (486, y + 25)])
    box(o, 490, y + 4, 110, 42, TINT[col], col, 1.6, 21)
    T(o, 545, y + 30, ans, 14, col, 700, "middle")
    y += 58
o.append('<defs><linearGradient id="gr" x1="0" x2="1"><stop offset="0" stop-color="#2a8a3e" stop-opacity="0.75"/>'
         '<stop offset="1" stop-color="#cf4a42" stop-opacity="0.75"/></linearGradient></defs>')
y += 6
o.append(f'<rect x="40" y="{y}" width="560" height="10" rx="5" fill="url(#gr)"/>')
T(o, 40, y + 32, "最简单、最可控", 12.5, GREEN, 700)
T(o, 600, y + 32, "最灵活、最贵、最难控", 12.5, RED, 700, "end")
save("23-choose", y + 52, o)

# ========== 图 3：同一件事，两种做法 ==========
o = [EXTRA]
title(o, "同一件事：换书申请", "DeepSeek，8 道题覆盖四条换书规则的各种组合")
COLS = [("做对", 290), ("请求模型", 385), ("token", 480), ("用时", 565)]
for s, x in COLS:
    T(o, x, 110, s, 13, MUTED, 400, "middle")
data = [("工作流", "规则写在代码里", BLUE, ["8/8", "16 次", "1597", "12 秒"]),
        ("Agent", "规则写在提示词里", AMBER, ["8/8", "19 次", "13501", "16 秒"])]
y = 122
for name, sub, col, vals in data:
    box(o, 40, y, 560, 58, "#ffffff", col, 1.6, 10)
    T(o, 56, y + 26, name, 16, col, 700)
    T(o, 56, y + 46, sub, 12, GRAY)
    for (_, x), v in zip(COLS, vals):
        T(o, x, y + 35, v, 15, INK, 700, "middle")
    y += 68
y += 10
T(o, 40, y + 10, "token：Agent 每一圈都重发系统提示词、规则、工具说明和整段对话", 13, INK, 700)
y += 28
MAXW = 380
for name, col, v in [("工作流", BLUE, 1597), ("Agent", AMBER, 13501)]:
    w = MAXW * v / 13501
    T(o, 100, y + 17, name, 13, INK, 400, "end")
    o.append(f'<rect x="116" y="{y + 2}" width="{w:.1f}" height="20" rx="4" fill="{col}"/>')
    T(o, 116 + w + 8, y + 18, str(v), 13, INK, 700)
    y += 32
y += 12
box(o, 40, y, 560, 104)
for k, s in enumerate(["• 准确率打平：四条规则、查一两次记录，对 DeepSeek 不难",
                       "• 工作流的规则判断是代码写死的，「保证对」；Agent 是读了提示词推出来的，「这次对了」",
                       "• 真正的差别在成本：同样做对，Agent 花了约 8 倍的 token"]):
    T(o, 56, y + 28 + k * 26, s, 12.5, INK)
save("23-result", y + 126, o)
print("ok")
