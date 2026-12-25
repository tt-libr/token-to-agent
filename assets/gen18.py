"""生成 18 篇的图：python3 assets/gen18.py

前两张的例子是街角书店；
混合检索图的名次和得分来自 rag_upgrade.py 输出里的【混合检索】一段；
第三张的数据读自 code/18-rag-advanced/results.json（rag_upgrade.py 跑出来的每题前 3 名）。
"""
import json
from pathlib import Path

from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, PURPLE, RED, SOFT, TINT, save

HERE = Path(__file__).resolve().parent
MUTED = "#8b949e"


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start"):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


# ========== 图 1：检索前、检索时、检索后 ==========
o = []
title(o, "把 RAG 调准：检索前、检索时、检索后", "每一招对付一类找不准的问题")
stages = [(BLUE, "检索前", [("分块", "一块讲清一件事；书目写成完整的句子"),
                           ("查询改写", "补全多轮、换成资料的说法、拆子问题")]),
          (GREEN, "检索时", [("混合检索", "按意思找 + 按字面找，用 RRF 按名次合并")]),
          (AMBER, "检索后", [("重排", "先海选几块，再把问题和每块放在一起细读")])]
y = 96
for k, (color, head, items) in enumerate(stages):
    h = 52 + len(items) * 46
    o.append(f'<rect x="40" y="{y}" width="560" height="{h}" rx="12" fill="{TINT[color]}" stroke="{color}" stroke-width="1.5"/>')
    o.append(f'<rect x="40" y="{y}" width="6" height="{h}" rx="3" fill="{color}"/>')
    T(o, 60, y + 30, head, 15, color, 700)
    for i, (a, b) in enumerate(items):
        yy = y + 40 + i * 46
        o.append(f'<rect x="140" y="{yy}" width="444" height="38" rx="9" fill="#ffffff" stroke="{color}" stroke-width="1.2"/>')
        T(o, 156, yy + 25, a, 14, INK, 700)
        T(o, 236, yy + 25, b, 13, GRAY)
    y += h
    o.append(f'<line x1="320" y1="{y + 4}" x2="320" y2="{y + 20}" stroke="{GRAY}" stroke-width="2" marker-end="url(#ag)"/>')
    y += 24
o.append(f'<rect x="40" y="{y}" width="560" height="74" rx="12" fill="{TINT[PURPLE]}" stroke="{PURPLE}" stroke-width="1.5"/>')
T(o, 60, y + 30, "全程：评估", 15, PURPLE, 700)
T(o, 60, y + 56, "固定一套测试题；先评「查」（召回率、第一名命中率），再评「答」；一次只改一处", 12.5, INK)
save("18-pipeline", y + 98, o)

# ========== 图 2：混合检索 ==========
o = []
title(o, "按字面找，再按名次合并", "问：你们卖二手书吗？（32 块资料）")
T(o, 40, 116, "BM25 的三条规则", 16, INK, 700)
rules = [("① 问题里的词，块里出现得越多，分越高", ""),
         ("② 越少见的词越值钱", "「二手」整个资料柜只有一块有，对上了很说明问题"),
         ("③ 长块打点折扣", "不能因为长、包含的词多就占便宜")]
y = 146
for a, b in rules:
    T(o, 56, y, a, 14, INK, 700)
    if b:
        T(o, 76, y + 24, b, 12.5, GRAY)
        y += 24
    y += 32
T(o, 40, y + 6, "两份名单只看名次：第 n 名得 1/(60+n) 分，加起来再排", 15, INK, 700)
y += 38
for x, s, a in [(56, "块", "start"), (330, "embedding", "middle"), (430, "BM25", "middle"), (530, "合并得分", "middle")]:
    T(o, x, y, s, 12.5, MUTED, 400, a)
rows = [("二手书区", "第 5", "第 1", "1/65 + 1/61 ≈ 0.0318", True),
        ("留书", "第 1", "—", "1/61 ≈ 0.0164", False),
        ("礼品包装", "第 2", "—", "1/62 ≈ 0.0161", False)]
y += 14
for name, e, b, s, win in rows:
    o.append(f'<rect x="40" y="{y}" width="560" height="38" rx="8" fill="{TINT[GREEN] if win else SOFT}"/>')
    T(o, 56, y + 25, name, 14, INK, 700)
    T(o, 330, y + 25, e, 14, INK, 400, "middle")
    T(o, 430, y + 25, b, 14, INK, 400, "middle")
    T(o, 530, y + 25, s, 13.5, GREEN if win else INK, 700 if win else 400, "middle")
    y += 46
T(o, 44, y + 6, "（— 表示一个词都没对上，不进 BM25 的名单）", 12, MUTED)
y += 26
o.append(f'<rect x="40" y="{y}" width="560" height="78" rx="12" fill="#ffffff" stroke="{LINE}"/>')
T(o, 58, y + 31, "• embedding 认得「帮忙包一下」就是「礼品包装」，BM25 认得「二手」就是「二手」", 12.5, INK)
T(o, 58, y + 57, "• 两边分数不是一个尺子，所以只看名次；两边都靠前的块排到最前面", 12.5, INK)
save("18-hybrid", y + 102, o)

# ========== 图 3：五个版本，难题逐个看 ==========
res = json.loads((HERE.parent / "code" / "18-rag-advanced" / "results.json").read_text(encoding="utf-8"))
tests, top3 = res["tests"], res["top3"]
VERS = ["1", "2", "3", "4", "5"]


def state(t, top):
    if not all(g in top for g in t["gold"]):
        return "miss"
    return "top1" if top[0] in t["gold"] else "in3"


hard = [i for i, t in enumerate(tests) if any(state(t, top3[v][i]) != "top1" for v in VERS)]
STYLE = {"top1": (GREEN, "✓"), "in3": (AMBER, "◐"), "miss": (RED, "✗")}
o = []
title(o, "五个版本，同一套 24 道测试题", f"只列出至少有一个版本没答好的 {len(hard)} 道，其余 {len(tests) - len(hard)} 道五个版本都对")
X0, CW = 250, 70
heads = [("v1", "原话"), ("v2", "书目成句"), ("v3", "+改写"), ("v4", "+混合"), ("v5", "+重排")]
for k, (a, b) in enumerate(heads):
    cx = X0 + k * CW + CW / 2
    T(o, cx, 110, a, 14, INK, 700, "middle")
    T(o, cx, 128, b, 11.5, GRAY, 400, "middle")
y = 142
short = {"周一下午去店里，能买到《三体》吗？": "周一下午能买到《三体》吗？",
         "我们公司想买 30 本书当年会礼物，有优惠吗？": "公司买 30 本，有优惠吗？"}
for i in hard:
    t = tests[i]
    T(o, 40, y + 26, short.get(t["q"], t["q"]), 13.5, INK)
    for k, v in enumerate(VERS):
        color, mark = STYLE[state(t, top3[v][i])]
        x = X0 + k * CW
        o.append(f'<rect x="{x + 6}" y="{y + 4}" width="{CW - 12}" height="32" rx="7" fill="{TINT[color]}" stroke="{color}" stroke-width="1"/>')
        T(o, x + CW / 2, y + 26, mark, 16, color, 700, "middle")
    y += 42
o.append(f'<line x1="40" y1="{y + 6}" x2="600" y2="{y + 6}" stroke="{LINE}"/>')
y += 10
for name, fn in [("全部找到@3", lambda t, top: state(t, top) != "miss"),
                 ("第一名命中", lambda t, top: top[0] in t["gold"])]:
    T(o, 40, y + 26, name, 13.5, INK, 700)
    for k, v in enumerate(VERS):
        n = sum(fn(t, top) for t, top in zip(tests, top3[v]))
        T(o, X0 + k * CW + CW / 2, y + 26, f"{n}/{len(tests)}", 14, INK, 700, "middle")
    y += 34
y += 12
for k, (st, label) in enumerate([("top1", "排第一的就是需要的块"), ("in3", "进了前 3，但不是第一"), ("miss", "需要的块没找全")]):
    color, mark = STYLE[st]
    x = 40 + k * 190
    o.append(f'<rect x="{x}" y="{y}" width="24" height="22" rx="5" fill="{TINT[color]}" stroke="{color}"/>')
    T(o, x + 12, y + 16, mark, 13, color, 700, "middle")
    T(o, x + 32, y + 16, label, 12.5, GRAY)
save("18-result", y + 46, o)
