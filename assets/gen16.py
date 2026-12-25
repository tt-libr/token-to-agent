"""生成 16 篇的图：python3 assets/gen16.py

格式是书店的 {"意图", "书名", "数量"}，约束解码那张的数字取自 code/16-structured-output/structured.py 的真实输出。
"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, RED, TINT, save

MUTED = "#8b949e"


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start", strike=False):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    deco = ' text-decoration="line-through"' if strike else ""
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}"{deco}>{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def card(o, x, y, w, h, color):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{TINT[color]}" stroke="{color}" stroke-width="1.5"/>')
    o.append(f'<rect x="{x}" y="{y}" width="5" height="{h}" rx="2" fill="{color}"/>')


def down(o, x, y1, y2):
    o.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{GRAY}" stroke-width="2" marker-end="url(#ag)"/>')


# ========== 图 1：三层办法 ==========
o = []
title(o, "让格式不出错的三层办法", "越往下越可靠；三层可以叠着用")
layers = [
    (BLUE, "第一层：prompt 和例子", "写死格式、给完整样例、加例子、温度调低、打开 JSON 模式",
     "效果：出错率能压低，但只是「请求」，保证不了"),
    (AMBER, "第二层：校验 + 重试", "程序检查：能不能解析、字段对不对、每个值合不合规则",
     "不合格：先自己清理，还不行就带着错误信息让它重写，再不行就兜底"),
    (GREEN, "第三层：约束解码", "每写一个 token 之前，推理程序把「写了就会坏格式」的 token 划掉",
     "效果：格式百分之百符合规定，但只管格式，不管内容对不对"),
]
y = 100
for i, (c, head, line1, line2) in enumerate(layers):
    card(o, 40, y, 560, 96, c)
    T(o, 60, y + 32, head, 17, c, 700)
    T(o, 60, y + 60, line1, 13.5, INK)
    T(o, 60, y + 84, line2, 13, GRAY)
    y += 96
    if i < 2:
        down(o, 320, y + 2, y + 18)
        y += 22
y += 18
o.append(f'<rect x="40" y="{y}" width="560" height="54" rx="12" fill="#f6f8fa" stroke="{LINE}"/>')
T(o, 320, y + 33, "为什么 prompt 保证不了：它只能把错的 token 压低，压不到 0", 14.5, INK, 700, "middle")
save("16-layers", y + 78, o)

# ========== 图 2：约束解码 ==========
o = []
title(o, "约束解码：抽签之前，先把走不通的 token 划掉", '格式：{"意图": 四选一, "书名": "……", "数量": 整数}')
T(o, 40, 112, "① 推理程序手里有一张路线图（状态机）", 16, INK, 700)


def node(x, y, w, s):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="#ffffff" stroke="{INK}" stroke-width="1.5"/>')
    T(o, x + w / 2, y + 22, s, 13, INK, 700, "middle")


def link(x1, y1, x2, y2, color=GRAY, mk=True):
    m = ' marker-end="url(#ag)"' if mk else ""
    o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.8"{m}/>')


cy = 186
node(40, cy - 17, 52, "起点")
link(92, cy, 118, cy)
node(120, cy - 17, 118, '写 {"意图": "')
link(238, cy, 262, cy)
node(264, cy - 17, 70, "选意图")
paths = ["找 → 书", "预 → 订", "投 → 诉", "其 → 他"]
for k, pth in enumerate(paths):
    py = cy - 51 + k * 34
    link(334, cy, 372, py, GREEN, False)
    T(o, 380, py + 5, pth, 14, GREEN, 700)
    link(446, py, 484, cy, GREEN, False)
node(486, cy - 17, 114, "写书名、数量…")
T(o, 40, 272, "每一站只有几条路；一个 token 可能有好几个字，要逐个放上去走，走得通才允许", 13, GRAY)

T(o, 40, 312, "② 留言「你们几点关门？」写到「选意图」这一站：真实可能性表", 16, INK, 700)
rows = [("其他", 94.3, True, "保留 → 99%", "能走完「其他」"),
        ("询问", 2.9, False, "划掉", "没有以「询」开头的路"),
        ("咨询", 1.3, False, "划掉", "没有以「咨」开头的路"),
        ("投诉", 0.6, True, "保留 → 1%", "能走完「投诉」"),
        ("查询", 0.4, False, "划掉", "没有以「查」开头的路"),
        ("问", 0.1, False, "划掉", "没有以「问」开头的路")]
y, X0, SC = 330, 110, 2.3
for lab, v, keep, act, why in rows:
    T(o, X0 - 14, y + 18, lab, 15, INK, 700, "end", strike=not keep)
    col = GREEN if keep else RED
    w = max(v * SC, 3)
    o.append(f'<rect x="{X0}" y="{y + 4}" width="{w:.1f}" height="20" rx="3" fill="{col}" fill-opacity="{0.75 if keep else 0.6}"/>')
    T(o, X0 + w + 8, y + 19, f"{v:g}%", 13, INK, 700)
    T(o, 410, y + 19, act, 13.5, col, 700)
    T(o, 600, y + 19, why, 12.5, GRAY, 400, "end")
    y += 32
y += 12
o.append(f'<rect x="40" y="{y}" width="560" height="112" rx="12" fill="#f6f8fa" stroke="{LINE}"/>')
for i, s in enumerate(["• 做法：不允许的 token，分数改成负无穷，换算出来可能性正好是 0",
                       "• 发生在模型外面的推理程序里：模型一个参数没动，也不知道被限制了",
                       "• 真正的工具会提前算好「每一站允许哪些 token」，生成时直接查表"]):
    T(o, 60, y + 32 + i * 30, s, 13.5, INK)
save("16-constrained", y + 136, o)
