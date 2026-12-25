"""生成 08 篇的四张图：python3 assets/gen08.py

图 1 的回答 token 来自 01 篇 DeepSeek 的真实生成过程；图 2、图 4 的形状和数字来自
code/08-kv-cache/kv_cache_qwen.py 的真实输出。
"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, SOFT, TINT, W, arrow, box, save, text, title

# ========== 图 1：不开缓存 vs 开缓存 ==========
o = []
title(o, "每一轮要算哪些位置", "顾客问完问题，模型一个 token 一个 token 往下写（DeepSeek 的真实回答）")
TOK = ["顾客的问题", "有", "。《", "球"]
OUT = ["有", "。《", "球", "状"]
CW = [150, 56, 56, 56]
X0 = 86


def panel(y0, label, cached):
    text(o, 32, y0, label, 16, INK, 700)
    for r in range(4):
        y = y0 + 18 + r * 46
        text(o, 32, y + 25, f"第 {r + 1} 轮", 13, GRAY)
        x = X0
        for c in range(r + 1):
            new = (c == r)
            if cached and not new:
                color, fill, note = GREEN, TINT[GREEN], "取缓存"
            else:
                color, fill, note = (BLUE, TINT[BLUE], "") if r == 0 else (AMBER, TINT[AMBER], "")
            box(o, x, y, CW[c] - 6, 36, color, fill=fill, rx=7)
            text(o, x + (CW[c] - 6) / 2, y + 23, TOK[c], 14, INK if not (cached and not new) else GRAY, 700 if new else 400, "middle")
            x += CW[c]
        arrow(o, x + 2, y + 18, x + 30, y + 18)
        text(o, x + 38, y + 23, f"写出「{OUT[r]}」", 13, INK)
    return y0 + 18 + 4 * 46


y = panel(112, "不开缓存：每一轮把所有位置从头算一遍", cached=False)
text(o, 32, y + 14, "写 1000 个 token，一共要算 1 + 2 + … + 1000 ≈ 50 万个位置", 13, GRAY)
y = panel(y + 58, "开缓存：每一轮只算新来的那一个", cached=True)
text(o, 32, y + 14, "写 1000 个 token，一共只算 1000 个位置", 13, GRAY)
# 图例
ly = y + 40
for i, (color, label) in enumerate([(BLUE, "第 1 轮读问题（Prefill）"), (AMBER, "这一轮要算"), (GREEN, "从缓存里取，不用算")]):
    lx = 32 + i * 196
    box(o, lx, ly, 18, 18, color, fill=TINT[color], rx=4)
    text(o, lx + 26, ly + 14, label, 13, GRAY)
save("08-kv-cache", ly + 44, o)

# ========== 图 2：缓存里存了什么 ==========
o = []
title(o, "KV 缓存里存了什么", "Qwen2.5-0.5B 读完顾客的问题后，第 1 层的缓存：形状 [1, 2, 10, 64]")
POS = ["有没有", "像", "《", "三", "体", "》", "这样的", "科幻", "小说", "？"]
CX0, CWID, CH = 118, 44, 26
y = 108
for i, p in enumerate(POS):
    text(o, CX0 + i * CWID + CWID / 2 - 3, y, p, 11 if len(p) > 2 else 12, GRAY, anchor="middle")
text(o, CX0 + 10 * CWID + CWID / 2 - 3, y, "新写的", 11, AMBER, 700, "middle")
y += 12
rows = [("K", "第 1 份", BLUE), ("K", "第 2 份", BLUE), ("V", "第 1 份", GREEN), ("V", "第 2 份", GREEN)]
for r, (kv, part, color) in enumerate(rows):
    ry = y + r * (CH + 8) + (10 if r >= 2 else 0)
    text(o, 32, ry + 18, f"{kv}  {part}", 13, INK, 700)
    for i in range(10):
        box(o, CX0 + i * CWID, ry, CWID - 6, CH, color, fill=TINT[color], rx=5)
    box(o, CX0 + 10 * CWID, ry, CWID - 6, CH, AMBER, fill="#ffffff", rx=5, dash=True)
    text(o, CX0 + 10 * CWID + CWID / 2 - 3, ry + 18, "+1", 12, AMBER, 700, "middle")
yb = y + 4 * (CH + 8) + 40
notes = [
    "每个格子是 64 个数",
    "每个位置一列：后面的 token 要和前面每个 token 逐个打分",
    "每层存 2 份 K、V：14 个头分成 2 组，每组共用一份（第 06 篇的 GQA）",
    "24 层各存一份：同一个 token 的向量每过一层都会变，K、V 也跟着变",
    "每写一个新 token，每一层、每一份的末尾都追加一格",
]
for i, n in enumerate(notes):
    text(o, 32, yb + i * 24, "· " + n, 13, GRAY if i < 4 else AMBER, 400 if i < 4 else 700)
yb += len(notes) * 24 + 8
box(o, 32, yb, W - 64, 44, GRAY, fill=SOFT)
text(o, W / 2, yb + 28, "每个 token：2（K 和 V）× 24 层 × 2 份 × 64 个数 = 6144 个数", 14, INK, 700, "middle")
save("08-cache-layout", yb + 70, o)

# ========== 图 3：Prefill 为什么能并行 ==========
o = []
title(o, "后面依赖前面，为什么还能同时算？", "依赖是按层排队的，不是按 token 排队的")
P = ["有没有", "像", "《", "三"]
GX0, GW, GH, GAP = 150, 110, 40, 92
names = [("第 2 层输出", "b"), ("第 1 层输出", "a"), ("查表得到的向量", "e")]
ys = {}
for r, (lab, sym) in enumerate(names):
    yy = 110 + r * GAP
    ys[sym] = yy
    text(o, 32, yy + 25, lab, 13, GRAY)
    for i in range(4):
        color = GRAY if sym == "e" else (BLUE if sym == "a" else AMBER)
        box(o, GX0 + i * GW, yy, GW - 20, GH, color, fill=SOFT if sym == "e" else TINT[color], rx=8)
        text(o, GX0 + i * GW + (GW - 20) / 2, yy + 25, f"{sym}{i + 1}", 15, INK, 700, "middle")
# a3 依赖 e1、e2、e3
for i in range(3):
    o.append(f'<line x1="{GX0 + i * GW + (GW - 20) / 2}" y1="{ys["e"]}" x2="{GX0 + 2 * GW + (GW - 20) / 2}" '
             f'y2="{ys["a"] + GH}" stroke="{BLUE}" stroke-width="1.6" marker-end="url(#ab)"/>')
text(o, GX0 + 2 * GW + (GW - 20) / 2 + 52, ys["a"] + GH + 30, "a3 = 看(e1, e2, e3)", 13, BLUE, 700, "start")
# 底部 token
for i, p in enumerate(P):
    text(o, GX0 + i * GW + (GW - 20) / 2, ys["e"] + GH + 24, p, 13, GRAY, anchor="middle")
# 说明
yb = ys["e"] + GH + 56
lines = [
    ("a3 要的是 e1、e2、e3，也就是前面 token 在这一层的输入，一开始就全有了", BLUE),
    ("所以同一层的 a1～a4 可以同时算：同一层里并行", BLUE),
    ("第 2 层要用 a1～a4，得等第 1 层全部算完：层和层之间排队", AMBER),
]
for i, (s, c) in enumerate(lines):
    text(o, 32, yb + i * 26, "· " + s, 13, c, 700 if i else 400)
save("08-prefill-parallel", yb + 3 * 26 + 20, o)

# ========== 图 4：每个 token 的 KV 缓存有多大 ==========
o = []
title(o, "每个 token 的 KV 缓存有多大", "每个数按 2 个字节算；数字来自各模型公开的配置")
data = [("Llama 2 7B", "32 层 × 32 份，不共用", 512), ("Qwen2.5-7B", "28 层 × 4 份（GQA）", 56),
        ("DeepSeek-V3", "6710 亿参数，压缩存（MLA）", 69), ("Qwen2.5-0.5B", "24 层 × 2 份（GQA）", 12)]
BX, BMAX = 210, 330
for i, (name, note, kb) in enumerate(data):
    yy = 108 + i * 62
    text(o, 32, yy + 16, name, 14, INK, 700)
    text(o, 32, yy + 36, note, 12, GRAY)
    w = max(4, kb / 512 * BMAX)
    o.append(f'<rect x="{BX}" y="{yy + 4}" width="{w}" height="26" rx="4" fill="{BLUE}"/>')
    text(o, BX + w + 8, yy + 23, f"{kb} KB", 14, INK, 700)
yb = 108 + 4 * 62 + 6
o.append(f'<line x1="{BX}" y1="100" x2="{BX}" y2="{yb - 10}" stroke="{LINE}" stroke-width="1.5"/>')
text(o, 32, yb + 14, "假如都读 3.2 万个 token：Llama 2 7B 要 16 GB，比模型本身还大；Qwen2.5-7B 只要 1.8 GB", 13, GRAY)
save("08-memory", yb + 40, o)
print("ok")
