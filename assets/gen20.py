"""生成 20 篇的三张图：python3 assets/gen20.py

前两张的例子是书店助手；
第三张的数据读自 code/20-tool-design/results.json（compare_tools.py 跑出来的每题对错）。
"""
import json
from pathlib import Path

from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, PURPLE, RED, SOFT, TINT, save

HERE = Path(__file__).resolve().parent
MONO = 'font-family="Menlo, Consolas, monospace"'
MUTED = "#8b949e"


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start", mono=False):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    f = f" {MONO}" if mono else ""
    if mono:   # SVG 会吞掉行首空格，换成不换行空格才能保留缩进
        s = s.replace(" ", "\u00a0")
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}"{f}>{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def box(o, x, y, w, h, fill="#f6f8fa", stroke=LINE, sw=1.0, rx=10):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


# ========== 图 1：模型眼里，工具只是一份说明书 ==========
o = []
title(o, "模型眼里，工具只是一份说明书", "它看不到你的代码；名字、描述、参数、返回结果，都是 prompt")
parts = [(BLUE, "名字", "动词 + 对象；不用 query、handle 这种万能词；前缀统一",
          [("hold_book", True)]),
         (GREEN, "描述", "做什么、什么时候用（写进顾客的说法）、不做什么、限制",
          [("把一本店里有货的书先留着，保留到第二天打烊。", False),
           ("顾客说「帮我留着」「先别卖」「预留一本」时用。", False),
           ("没货的书留不了，要用 create_reservation 预订。", False)]),
         (AMBER, "参数", "模型从对话里拿得到；能选就别让它写；不该它填的别放",
          [("title：书名，比如 三体（编号由程序转换）", True)]),
         (PURPLE, "返回结果", "只给需要的字段，翻成人话；错误信息要能指导下一步",
          [("{\"结果\": \"已留好一本《球状闪电》\"}", True),
           ("出错：\"《流浪地球》现在没货，留不了，可以预订\"", True)])]
y = 96
for color, name, rule, lines in parts:
    h = 58 + len(lines) * 22
    box(o, 40, y, 560, h, TINT[color], color, 1.5, 12)
    o.append(f'<rect x="40" y="{y}" width="6" height="{h}" rx="3" fill="{color}"/>')
    T(o, 60, y + 28, name, 16, color, 700)
    T(o, 150, y + 27, rule, 12, GRAY)
    for k, (ln, mono) in enumerate(lines):
        T(o, 60, y + 54 + k * 22, ln, 12.5, INK, 400, "start", mono)
    y += h + 12
box(o, 40, y, 560, 52)
T(o, 320, y + 32, "写工具说明，就是在写 prompt：15 篇「把话说清楚」全都适用", 14, INK, 700, "middle")
save("20-anatomy", y + 74, o)

# ========== 图 2：工具该分多细 ==========
o = []
title(o, "工具该分多细：按顾客要办的事来分", "不照搬后端接口，也不塞进一个万能工具")
cols = [(RED, "照搬后端接口", ["get_book", "get_book_stock", "get_book_price", "get_reservation", "update_reservation"],
         ["问一句「还有吗、多少钱」，", "要连调 2 个"]),
        (GREEN, "按顾客要办的事", ["get_stock", "get_reservation", "hold_book", "create_reservation", "cancel_reservation"],
         ["一件事一个工具；", "只读和改数据的分开"]),
        (RED, "一个万能工具", ["manage_book(", "  action: 查询|留书|", "    预订|取消,", "  title,", "  reservation_id,", "  reason, ...)"],
         ["参数一大堆容易填乱；", "查询和留书的权限分不开"])]
for i, (color, head, items, note) in enumerate(cols):
    x = 40 + i * 190
    box(o, x, 100, 180, 248, TINT[color], color, 1.5, 12)
    T(o, x + 90, 128, head, 14, color, 700, "middle")
    for k, it in enumerate(items):
        T(o, x + 14, 160 + k * 24, it, 11.5, INK, 400, "start", True)
    for k, n in enumerate(note):
        T(o, x + 90, 308 + k * 20, n, 12, color, 700, "middle")
box(o, 40, 366, 560, 80)
T(o, 56, 396, "• 总是一起用的合并；容易混的合并，或者在描述里划清边界", 13)
T(o, 56, 422, "• 工具多了：按场景只给一部分，用不上的直接拿掉", 13)
save("20-granularity", 468, o)

# ========== 图 3：三套写法，同一套 21 道测试题 ==========
res = json.loads((HERE.parent / "code" / "20-tool-design" / "results.json").read_text(encoding="utf-8"))
VERS = [("A", "照搬后端"), ("A2", "只改参数"), ("B", "按原则写")]
rows = [i for i in range(len(res["tests"])) if not all(res[v][i]["ok"] for v, _ in VERS)]
o = []
title(o, "三套写法，同一套 21 道测试题", f"只列出至少一套写法没办对的 {len(rows)} 道，其余 {len(res['tests']) - len(rows)} 道三套都对")
X0, CW = 330, 90
for k, (v, sub) in enumerate(VERS):
    cx = X0 + k * CW + CW / 2
    T(o, cx, 110, v, 14, INK, 700, "middle")
    T(o, cx, 128, sub, 11.5, GRAY, 400, "middle")
y = 140
for i in rows:
    T(o, 40, y + 24, res["tests"][i], 12.5, INK)
    for k, (v, _) in enumerate(VERS):
        ok = res[v][i]["ok"]
        color, mark = (GREEN, "✓") if ok else (RED, "✗")
        x = X0 + k * CW
        o.append(f'<rect x="{x + 8}" y="{y + 4}" width="{CW - 16}" height="28" rx="7" fill="{TINT[color]}" stroke="{color}" stroke-width="1"/>')
        T(o, x + CW / 2, y + 24, mark, 15, color, 700, "middle")
    y += 36
o.append(f'<line x1="40" y1="{y + 6}" x2="600" y2="{y + 6}" stroke="{LINE}"/>')
y += 10
T(o, 40, y + 26, "办对", 13.5, INK, 700)
for k, (v, _) in enumerate(VERS):
    n = sum(r["ok"] for r in res[v])
    T(o, X0 + k * CW + CW / 2, y + 26, f"{n}/{len(res[v])}", 14, INK, 700, "middle")
y += 44
box(o, 40, y, 560, 76, SOFT, LINE, 1, 12)
T(o, 56, y + 30, "• A 错的 10 道是同一个原因：参数要书的编号，顾客只说书名", 12.5, INK)
T(o, 56, y + 54, "• A2 剩下的 1 道：把「预订」当成了 reserve（预留）", 12.5, INK)
save("20-result", y + 98, o)
