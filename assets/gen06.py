"""生成 06 篇的两张图：python3 assets/gen06.py

图 1 的数字和 code/06-position-multihead/rope_toy.py 的输出一致；
图 2 的百分比来自 real_qwen.py 的真实输出（Qwen2.5-0.5B-Instruct 的三个头）。
"""
import math

from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, SOFT, TINT, W, box, save, text, title

# ========== 图 1：RoPE 按位置转箭头 ==========
o = []
title(o, "RoPE：像摩天轮上的座舱", "第 n 位转 n × 15°（为了好算取的数）；这里假设转之前 Q、K 方向相同")
panels = [(("「问」在第 2 位（K）", "「店员」在第 3 位（Q）"), 2, 3),
          (("两个都往后挪 100 位", "第 102 位和第 103 位"), 102, 103),
          (("「问」在第 2 位（K）", "「店员」在第 6 位（Q）"), 2, 6)]
R, CY = 62, 220
for n, (label, a, b) in enumerate(panels):
    cx = 110 + n * 210
    text(o, cx, 108, label[0], 13, INK, 700, "middle")
    text(o, cx, 128, label[1], 13, INK, 700, "middle")
    o.append(f'<circle cx="{cx}" cy="{CY}" r="{R}" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
    o.append(f'<line x1="{cx - R - 8}" y1="{CY}" x2="{cx + R + 8}" y2="{CY}" stroke="{LINE}"/>')
    o.append(f'<line x1="{cx}" y1="{CY - R - 8}" x2="{cx}" y2="{CY + R + 8}" stroke="{LINE}"/>')
    for pos, col, name in [(a, AMBER, "K"), (b, BLUE, "Q")]:     # 排在后面的 token 拿 Q 去看前面 token 的 K
        ang = math.radians((pos * 15) % 360)
        x2, y2 = cx + R * math.cos(ang), CY - R * math.sin(ang)
        o.append(f'<line x1="{cx}" y1="{CY}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="3" stroke-linecap="round"/>')
        o.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="4.5" fill="{col}"/>')
        lx, ly = cx + (R + 18) * math.cos(ang), CY - (R + 18) * math.sin(ang)
        text(o, f"{lx:.1f}", f"{ly + 5:.1f}", name, 13, col, 700, "middle")
    d = (b - a) * 15
    text(o, cx, CY + R + 40, f"转了 {a * 15 % 360}° 和 {b * 15 % 360}°", 12, GRAY, anchor="middle")
    text(o, cx, CY + R + 62, f"差 {d}°，打分 {math.cos(math.radians(d)):.2f}", 14, GREEN if d == 15 else INK, 700, "middle")
y = CY + R + 92
box(o, 40, y, 560, 70, GRAY, fill=SOFT)
text(o, 56, y + 28, "前两组隔的都是 1 位，不管在句首还是第 100 多位，打分都一样", 14)
text(o, 56, y + 52, "第三组隔了 4 位，夹角变大，打分就变了：RoPE 让打分带上了「隔了几位」", 14)
save("06-rope", y + 92, o)

# ========== 图 2：真实的三个头 ==========
o = []
title(o, "同一句话，不同的头在看不同的东西", "Qwen2.5-0.5B 里的三个头，每一行是一个 token 在做注意力")
toks = ["有没有", "像", "《", "三", "体", "》", "这样的", "科幻", "小说", "？"]
heads = [
    ("第 9 层第 8 个头", "看紧挨着的前一个", [[100], [81, 19], [4, 96, 0], [3, 5, 92, 0], [2, 0, 4, 94, 0], [1, 0, 0, 8, 90, 0],
      [9, 0, 0, 0, 24, 66, 1], [9, 0, 0, 0, 0, 7, 84, 0], [4, 0, 0, 0, 0, 0, 2, 93, 0], [9, 0, 0, 0, 0, 0, 0, 13, 76, 1]]),
    ("第 15 层第 14 个头", "「这样的」看书名", [[100], [97, 3], [96, 1, 3], [83, 2, 3, 12], [46, 0, 1, 5, 47], [31, 1, 3, 5, 37, 23],
      [18, 1, 2, 5, 57, 17, 1], [15, 0, 1, 2, 52, 5, 0, 25], [26, 1, 2, 3, 19, 11, 1, 19, 19], [49, 3, 3, 4, 7, 13, 3, 5, 8, 4]]),
    ("第 15 层第 4 个头", "大多停在第一个 token", [[100], [98, 2], [96, 1, 3], [93, 0, 2, 5], [89, 0, 1, 3, 7], [79, 2, 2, 1, 9, 7],
      [83, 0, 1, 1, 8, 6, 1], [80, 0, 1, 1, 4, 4, 1, 9], [81, 1, 2, 0, 2, 5, 1, 5, 3], [79, 2, 2, 0, 2, 6, 2, 1, 1, 4]]),
]
C, GY = 17, 150
X0 = [80, 265, 450]
for n, (name, note, M) in enumerate(heads):
    gx = X0[n]
    text(o, gx + C * 5, GY - 30, name, 13, INK, 700, "middle")
    text(o, gx + C * 5, GY - 12, note, 12, BLUE, 700, "middle")
    for i in range(10):
        if n == 0:
            text(o, gx - 6, GY + C * i + 13, toks[i], 11, AMBER if toks[i] == "这样的" else INK, 700 if toks[i] == "这样的" else 400, "end")
        for j in range(10):
            x0, y0 = gx + C * j, GY + C * i
            if j > i:
                o.append(f'<rect x="{x0}" y="{y0}" width="{C}" height="{C}" fill="#eceff2" stroke="#ffffff" stroke-width="1"/>')
            else:
                a = 0.05 + 0.9 * M[i][j] / 100
                o.append(f'<rect x="{x0}" y="{y0}" width="{C}" height="{C}" fill="{BLUE}" fill-opacity="{a:.2f}" stroke="#ffffff" stroke-width="1"/>')
    r = toks.index("这样的")
    o.append(f'<rect x="{gx - 1.5}" y="{GY + C * r - 1.5}" width="{C * (r + 1) + 3}" height="{C + 3}" rx="2" fill="none" stroke="{AMBER}" stroke-width="2"/>')
y = GY + C * 10 + 22
# 颜色图例：颜色越深，注意力越多
for k, p in enumerate([0, 25, 50, 75, 100]):
    o.append(f'<rect x="{220 + k * 44}" y="{y}" width="40" height="12" fill="{BLUE}" fill-opacity="{0.05 + 0.9 * p / 100:.2f}"/>')
    text(o, 240 + k * 44, y + 28, f"{p}%", 11, GRAY, anchor="middle")
text(o, 210, y + 11, "注意力", 12, GRAY, anchor="end")
y += 50
box(o, 40, y, 560, 92, GRAY, fill=SOFT)
text(o, 56, y + 28, "• 左：一条斜线，每个 token 主要看紧挨着的前一个（平均 86%）", 13)
text(o, 56, y + 52, "• 中：橙框里的「这样的」把 57% 给了「体」，「科幻」也在看「体」", 13)
text(o, 56, y + 76, "• 右：几乎都堆在第一个 token 上；336 个头里有 209 个，把一半以上给了它", 13)
save("06-multihead-real", y + 112, o)
print("ok")
