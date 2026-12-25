"""生成 25 篇的三张图：python3 assets/gen25.py

"同一个模型，两种工位"的对比图、长任务的修法图和实验结果图；
25-result 的每一格都来自 25 篇 harness_demo.py 的真实输出。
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


# ========== 图 1：同一个模型，两种工位 ==========
o = [EXTRA]
title(o, "同一个模型，两种工位", "模型一个参数都没变，变的是它外面那一整套东西")
L, R = 250, 470
box(o, 140, 96, 220, 36, TINT[RED], RED, 1.5, 10)
T(o, L, 120, "只有一个聊天窗口", 14.5, RED, 700, "middle")
box(o, 370, 96, 220, 36, TINT[GREEN], GREEN, 1.5, 10)
T(o, R + 10, 120, "准备好的工位（harness）", 14.5, GREEN, 700, "middle")
rows = [("规矩", "没人说，全靠猜", "一页工作须知", "规则文件"),
        ("进度", "不知道上次干到哪", "做完了哪些、卡在哪", "状态文件"),
        ("工具", "只能动嘴说", "能自己查、自己登记", "工具 / MCP"),
        ("开工", "先花半天摸情况", "开工前程序报一遍现状", "初始化脚本、开工报告"),
        ("检查", "干完自己说「好了」", "测过、程序核对过才算完", "清单 + 测试 + 程序把关"),
        ("等人", "要么直接改，要么一直等", "存好进度先停下，回了接着办", "进度存档")]
y = 142
for k, a, b, tag in rows:
    box(o, 40, y, 560, 52, "#ffffff", LINE, 1.2, 10)
    T(o, 58, y + 32, k, 14.5, INK, 700)
    T(o, L, y + 32, a, 13, GRAY, 400, "middle")
    T(o, R + 10, y + 23, b, 13, INK, 400, "middle")
    T(o, R + 10, y + 42, tag, 12, GREEN, 700, "middle")
    y += 58
y += 8
box(o, 40, y, 560, 72)
T(o, 56, y + 28, "• Agent = 模型 + Harness：模型是马，harness 是挽具、缰绳和车", 13, INK)
T(o, 56, y + 54, "• 框架是发动机；harness 是为一类活装好的整车", 13, INK)
save("25-desk", y + 94, o)

# ========== 图 2：长任务的四种翻车 ==========
o = [EXTRA]
title(o, "长任务的四种翻车，和对应的解法", "来自 Anthropic《Effective harnesses for long-running agents》")
T(o, 40, 108, "翻车方式", 12.5, MUTED)
T(o, 348, 108, "解法", 12.5, MUTED)
fails = [("① 一口吃成胖子", "写到一半前文满了，留下半成品", "功能清单 + 一次只做一条", "状态文件"),
         ("② 过早宣布完工", "看到做了不少，就说完成了", "清单里还有「未通过」，就没完工", "状态文件"),
         ("③ 没真测就打勾", "单元测试过了，用户一点就坏", "端到端测过才改「通过」；不许改考题", "状态文件 + 规则"),
         ("④ 留下烂摊子", "下个会话先花大量时间修环境", "开工先跑 init.sh；收工写日志、提交 git", "初始化脚本 + 状态文件")]
y = 118
for a, a2, b, b2 in fails:
    box(o, 40, y, 270, 58, TINT[RED], RED, 1.4, 10)
    T(o, 54, y + 25, a, 14, INK, 700)
    T(o, 54, y + 46, a2, 12, GRAY)
    line(o, [(312, y + 29), (344, y + 29)])
    box(o, 348, y, 252, 58, TINT[GREEN], GREEN, 1.4, 10)
    T(o, 362, y + 25, b, 12.5, INK, 700)
    T(o, 362, y + 46, b2, 12, GREEN, 700)
    y += 66
y += 14
T(o, 40, y + 6, "每个会话开工，都是同一套动作", 14, INK, 700)
y += 20
steps = [("读进度日志", "git 记录"), ("读功能清单", "挑一条"), ("跑 init.sh", "查环境"), ("只做这一条", "真测通过"), ("改清单", "写日志、提交")]
for j, (a, b) in enumerate(steps):
    x = 40 + j * 114
    box(o, x, y, 100, 52, TINT[BLUE], BLUE, 1.4, 10)
    T(o, x + 50, y + 23, a, 13, INK, 700, "middle")
    T(o, x + 50, y + 42, b, 11.5, GRAY, 400, "middle")
    if j < 4:
        line(o, [(x + 101, y + 26), (x + 112, y + 26)])
y += 70
box(o, 40, y, 560, 72)
T(o, 56, y + 28, "• 光靠压缩前文不够：压缩只解决「前文放不下」", 13, INK)
T(o, 56, y + 54, "• 出题和判卷的标准由人定，模型只能改「通过没通过」", 13, INK)
save("25-fixes", y + 94, o)

# ========== 图 3：接力处理 8 条留言 ==========
o = [EXTRA]
title(o, "同一个模型，接力处理 8 条留言", "DeepSeek；每个会话最多 8 次工具调用；共 4 个会话")
WORK, RE, DUP = "w", "r", "d"
STY = {WORK: (TINT[BLUE], BLUE, INK), RE: (SOFT, LINE, MUTED), DUP: (TINT[RED], RED, INK)}
look = [("列留言", RE)] + [(f"查{n}", RE) for n in (101, 104, 103, 102, 105)]
A = [([("列留言", WORK)] + [(f"查{n}", WORK) for n in (101, 104, 103, 102, 105)] + [("换101", WORK), ("换103", WORK)], "✂"),
     (look + [("换105", WORK), ("回M1", WORK)], "✂"),
     (look + [("回M1", DUP), ("回M2", WORK)], "✂"),
     (look + [("回M1", DUP), ("回M2", DUP)], "✂")]
B = [([("查101", WORK), ("换101", WORK), ("回M1", WORK), ("回M2", WORK), ("查104", WORK), ("回M3", WORK), ("查103", WORK), ("换103", WORK)], "✂"),
     ([("查103", RE), ("回M4", WORK), ("查102", WORK), ("回M5", WORK), ("回M6", WORK), ("查105", WORK), ("换105", WORK), ("回M7", WORK)], "✂"),
     ([("回M8", WORK)], "✓ 完毕"),
     (None, "")]
X0, CW = 102, 56


def grid(o, y, label, rows):
    T(o, 40, y + 4, label, 15, INK, 700)
    y += 18
    for i, (cells, end) in enumerate(rows):
        T(o, 40, y + 24, f"会话 {i + 1}", 13, GRAY)
        if cells is None:
            box(o, X0, y + 4, CW * 8 - 4, 32, "#ffffff", LINE, 1.2, 8)
            T(o, X0 + (CW * 8 - 4) / 2, y + 25, "开工报告：没有未处理的留言，不启动", 12.5, MUTED, 400, "middle")
        else:
            for j, (s, st) in enumerate(cells):
                fill, stroke, col = STY[st]
                box(o, X0 + j * CW, y + 4, CW - 4, 32, fill, stroke, 1.3, 7)
                T(o, X0 + j * CW + (CW - 4) / 2, y + 25, s, 12, col, 400, "middle")
        T(o, 600, y + 25, end, 12.5 if end != "✂" else 15, GREEN if "完毕" in end else GRAY, 700 if "完毕" in end else 400, "end")
        y += 40
    return y


y = grid(o, 104, "A 裸跑", A)
y = grid(o, y + 16, "B 有 harness", B)
y += 4
for j, (st, s) in enumerate([(WORK, "干活"), (RE, "重新摸情况"), (DUP, "重复回复")]):
    fill, stroke, _ = STY[st]
    box(o, X0 + j * 116, y, 16, 16, fill, stroke, 1.3, 4)
    T(o, X0 + j * 116 + 22, y + 13, s, 12, GRAY)
T(o, 600, y + 13, "✂ = 工具次数用完，强制结束", 12, MUTED, 400, "end")
y += 34
T(o, 380, y + 6, "A 裸跑", 13, MUTED, 400, "middle")
T(o, 520, y + 6, "B 有 harness", 13, MUTED, 400, "middle")
y += 16
metrics = [("回复了的留言", "2 / 8", "8 / 8", RED, GREEN),
           ("重复回复", "3", "0", RED, GREEN),
           ("重复登记换书", "0（系统记着「已登记」）", "0", INK, INK),
           ("总 token", "16857", "28670", INK, INK),
           ("每回复一条", "约 8400", "约 3600", INK, INK)]
for k, a, b, ca, cb in metrics:
    box(o, 40, y, 560, 34, "#ffffff", LINE, 1.2, 8)
    T(o, 56, y + 22, k, 13.5, INK, 700)
    T(o, 380, y + 22, a, 13.5, ca, 700 if ca != INK else 400, "middle")
    T(o, 520, y + 22, b, 13.5, cb, 700 if cb != INK else 400, "middle")
    y += 40
y += 6
box(o, 40, y, 560, 72)
T(o, 56, y + 28, "• A 每个会话 8 次里 6 次在重新摸情况；会话 3 和 4 一模一样，卡死了", 13, INK)
T(o, 56, y + 54, "• 外部系统记了的（已登记换书）模型能查到；没记的（已回复）只能靠 harness 记", 13, INK)
save("25-result", y + 94, o)
print("ok")
