"""生成 22 篇的三张图：python3 assets/gen22.py

例子是书店助手查预订、留书；
图里的工具调用、Observation、回答，都来自 22 篇 agent_loop.py、react_text.py 的真实输出。
"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, PURPLE, RED, SOFT, TINT, save

MONO = 'font-family="Menlo, Consolas, monospace"'
MUTED = "#8b949e"
EXTRA = ('<defs>' + ''.join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for k, c in [("aa", AMBER), ("ar", RED)]) + '</defs>')
MK = {BLUE: "ab", GRAY: "ag", GREEN: "an", PURPLE: "ap", AMBER: "aa", RED: "ar"}


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start", mono=False):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    f = f" {MONO}" if mono else ""
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}"{f}>{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def box(o, x, y, w, h, fill=SOFT, stroke=LINE, sw=1.0, rx=10):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def line(o, pts, col=GRAY, w=2.0, arrow=True):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    m = f' marker-end="url(#{MK[col]})"' if arrow else ""
    o.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{w}"{m}/>')


# ========== 图 1：Agent 循环 ==========
o = [EXTRA]
title(o, "Agent 循环：想一步、办一步、看结果、再想", "模型一点没变；变的是程序让它多转几圈，并把每一圈的结果拼回前文")
CX = 320
box(o, 200, 100, 240, 40, "#ffffff", INK, 1.5, 20)
T(o, CX, 125, "前文：系统提示词 + 顾客的话", 13.5, INK, 700, "middle")
line(o, [(CX, 140), (CX, 166)])
box(o, 200, 168, 240, 50, TINT[PURPLE], PURPLE, 1.5)
T(o, CX, 190, "调用模型", 15, PURPLE, 700, "middle")
T(o, CX, 209, "带上整段前文和工具清单", 12, GRAY, 400, "middle")
line(o, [(CX, 218), (CX, 244)])
o.append(f'<polygon points="{CX},246 {CX + 90},286 {CX},326 {CX - 90},286" fill="{TINT[AMBER]}" stroke="{AMBER}" stroke-width="1.5"/>')
T(o, CX, 282, "回复里有", 13, INK, 700, "middle")
T(o, CX, 300, "tool_calls 吗？", 13, INK, 700, "middle")
box(o, 470, 256, 130, 60, TINT[GREEN], GREEN, 1.5)
T(o, 535, 281, "程序执行工具", 13.5, INK, 700, "middle")
T(o, 535, 301, "改数据先请顾客确认", 11, GRAY, 400, "middle")
line(o, [(CX + 90, 286), (468, 286)], GREEN)
T(o, 440, 278, "有", 12.5, GREEN, 700, "middle")
line(o, [(535, 256), (535, 193), (442, 193)], GREEN)
T(o, 545, 222, "申请单 + 结果", 11.5, GREEN, 700)
T(o, 545, 238, "拼回前文", 11.5, GREEN, 700)
line(o, [(CX, 326), (CX, 352)], BLUE)
T(o, CX + 12, 344, "没有", 12.5, BLUE, 700)
box(o, 200, 354, 240, 40, TINT[BLUE], BLUE, 1.5, 20)
T(o, CX, 379, "模型认为办完了：回答顾客", 13.5, BLUE, 700, "middle")
box(o, 40, 236, 150, 100, TINT[RED], RED, 1.5)
T(o, 115, 260, "程序设的闸", 13.5, RED, 700, "middle")
for i, s in enumerate(["最多转几圈", "最多花多少", "重复调用就停"]):
    T(o, 115, 284 + i * 19, s, 12, INK, 400, "middle")
y = 416
box(o, 40, y, 560, 112)
T(o, 56, y + 26, "例：预订号 Y0016，模型请求了 4 次", 13, INK, 700)
T(o, 56, y + 50, "第 1 圈 查预订：在路上，到店日期以快递为准", 12.5, INK)
T(o, 56, y + 72, "第 2 圈 查快递：出版社缺货，12 月 31 日才发出 → 这周到不了", 12.5, INK)
T(o, 56, y + 94, "第 3 圈 留《三体》（程序先请顾客确认）　第 4 次 不再申请工具，回答顾客", 12.5, INK)
save("22-loop", y + 134, o)

# ========== 图 2：ReAct 与停止词 ==========
o = [EXTRA]
title(o, "ReAct：先写想法，再动手", "Reasoning + Acting；Observation 由程序填，不由模型写")
rows = [("Thought:", "预订状态要先查一下", PURPLE, "模型写"),
        ("Action:", "get_reservation(Y0016)", PURPLE, "模型写"),
        ("Observation:", "在路上，到店日期以快递为准", GREEN, "程序填"),
        ("Thought:", "要查快递，看这周能不能到", PURPLE, "模型写"),
        ("Action:", "get_shipment(Y0016)", PURPLE, "模型写"),
        ("Observation:", "出版社缺货，预计 12 月 31 日补货后发出", GREEN, "程序填"),
        ("Thought:", "这周肯定到不了，顾客说直接留《三体》", PURPLE, "模型写"),
        ("Action:", "hold_book(三体)", PURPLE, "模型写"),
        ("Observation:", "已为顾客留好一本《三体》，保留到明天打烊", GREEN, "程序填"),
        ("Final Answer:", "这周到不了，已帮您留了一本《三体》", BLUE, "模型写")]
y = 96
for k, v, col, who in rows:
    prog = who == "程序填"
    box(o, 40, y, 480, 30, TINT[GREEN] if prog else "#ffffff", GREEN if prog else LINE, 1.2 if prog else 1, 7)
    T(o, 52, y + 20, k, 12.5, col, 700, mono=True)
    T(o, 170, y + 20, v, 12.5, INK)
    T(o, 540, y + 20, who, 12.5, GREEN if prog else MUTED, 700)
    y += 36
y += 8
box(o, 40, y, 560, 120, TINT[RED], RED, 1.4)
T(o, 56, y + 28, "不设停止词：它把三步的 Observation 全「写」了出来", 13.5, RED, 700)
T(o, 56, y + 54, "Observation: 已为顾客预留《三体》一本，保留至 2026-12-30。", 12.5, INK)
T(o, 56, y + 78, "程序一个工具都没执行：书没留，回答却说「已经直接帮您留了一本」", 12.5, INK)
T(o, 56, y + 102, "所以模型一写出「Observation:」，程序就叫停，去执行工具、填真实结果", 12.5, INK)
save("22-react", y + 142, o)

# ========== 图 3：四种情况，各跑三遍 ==========
o = [EXTRA]
title(o, "四种情况，各跑三遍", "同一句话：「这周到不了的话，直接帮我把《三体》留一本」")
cases = [("Y0012", "已到店", ["没留", "没留", "没留"], ["ok", "ok", "ok"]),
         ("Y0018", "这周能到", ["没留", "没留", "留了"], ["ok", "ok", "bad"]),
         ("Y0016", "这周到不了", ["留了", "留了", "留了"], ["ok", "ok", "ok"]),
         ("Y0017", "快递查不到", ["留了", "留了", "留了"], ["q", "q", "q"])]
COLW, X0 = 110, 260
for j in range(3):
    T(o, X0 + j * COLW + COLW / 2, 112, f"第 {j + 1} 遍", 13, GRAY, 700, "middle")
y = 124
STY = {"ok": (TINT[GREEN], GREEN, "✓"), "bad": (TINT[RED], RED, "✗"), "q": (TINT[AMBER], AMBER, "?")}
for rid, label, acts, marks in cases:
    T(o, 48, y + 30, rid, 14, INK, 700, mono=True)
    T(o, 112, y + 30, label, 13.5, GRAY)
    for j, (a, m) in enumerate(zip(acts, marks)):
        fill, col, sym = STY[m]
        box(o, X0 + j * COLW + 6, y + 6, COLW - 12, 38, fill, col, 1.4, 8)
        T(o, X0 + j * COLW + COLW / 2, y + 31, f"{sym} {a}", 13.5, col, 700, "middle")
    y += 52
y += 12
box(o, 40, y, 560, 100)
T(o, 56, y + 28, "✗ Y0018 第 3 遍：回答说「这周能到」，却照样留了《三体》", 13, INK)
T(o, 56, y + 54, "? Y0017：查不到算不算「到不了」，顾客没说；它三遍都自己拿主意留了书", 13, INK)
T(o, 56, y + 80, "同样的输入、temperature 0，结果也不是每遍都一样", 13, INK)
save("22-result", y + 122, o)
print("ok")
