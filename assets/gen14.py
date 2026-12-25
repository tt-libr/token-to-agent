"""生成 14 篇的图：python3 assets/gen14.py

图 2 用的是 quantize.py 里真实用的那组数。
"""
from figlib import BLUE, GRAY, GREEN, INK, LINE, RED, save as _save

MUTED = "#8b949e"


def save(name, h, o):
    _save(name, h, o)


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start"):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def box(o, x, y, w, h, fill="#f6f8fa", stroke=LINE, sw=1, rx=10):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def line(o, x1, y1, x2, y2, color=LINE, w=1, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"{d}/>')


# ========== 图 1：模型多大、多快 ==========
o = []
title(o, "7B 模型：存得越省，越小也越快", "模型大小 = 数字个数 × 每个数字占几个字节")
X0, SC = 170, 13
rows = [("float32（4 字节）", 28), ("16 位（2 字节）", 14), ("8 位（1 字节）", 7), ("4 位（0.5 字节）", 3.5)]
y = 104
for i, (lab, gb) in enumerate(rows):
    T(o, X0 - 12, y + 19, lab, 13, INK, 700 if i == 3 else 400, "end")
    col = [MUTED, BLUE, BLUE, GREEN][i]
    o.append(f'<rect x="{X0}" y="{y + 4}" width="{gb * SC:.1f}" height="22" rx="3" fill="{col}" fill-opacity="0.8"/>')
    if gb >= 7:
        T(o, X0 + gb * SC - 8, y + 20, f"{gb:g} GB", 13, "#ffffff", 700, "end")
    else:
        T(o, X0 + gb * SC + 8, y + 20, f"{gb:g} GB", 13, INK, 700)
    y += 36
x = X0 + 16 * SC
line(o, x, 98, x, y + 2, RED, 1.5, "4 3")
T(o, x + 6, y + 16, "16 GB 内存的电脑", 12, RED, 700)
y += 36
T(o, 40, y + 14, "写一个字，要把全部参数从内存里读一遍", 15, INK, 700)
T(o, 40, y + 36, "以内存每秒能读 200 GB 的笔记本为例，每秒最多写几个字（理论上限）：", 12.5, GRAY)
y += 50
for lab, gb, col in [("16 位：每个字读 14 GB", 14, BLUE), ("4 位：每个字读 3.5 GB", 57, GREEN)]:
    T(o, X0 - 12, y + 19, lab, 13, INK, 400, "end")
    o.append(f'<rect x="{X0}" y="{y + 4}" width="{gb * 6:.1f}" height="22" rx="3" fill="{col}" fill-opacity="0.8"/>')
    T(o, X0 + gb * 6 + 8, y + 20, f"约 {gb} 个", 13, INK, 700)
    y += 36
y += 10
box(o, 40, y, 560, 54)
T(o, 320, y + 33, "代价：每个数都有一点误差，压得太狠，模型就变笨", 14, INK, 700, "middle")
save("14-size-speed", y + 76, o)

# ========== 图 2：档位与分组 ==========
o = []
title(o, "只有 15 个档位，怎么记数", "每个数挑最近的一档；每 32 个数一组，各定各的档位范围")


def panel(o, y, head, sub, lo, hi, pts, ticks, snap_col):
    T(o, 40, y + 16, head, 15, INK, 700)
    T(o, 40, y + 36, sub, 12.5, GRAY)
    LX, RX, LY = 70, 570, y + 84
    sx = lambda v: LX + (v - lo) / (hi - lo) * (RX - LX)
    line(o, LX, LY, RX, LY, GRAY, 1.5)
    for t in ticks:
        line(o, sx(t), LY - 8, sx(t), LY + 8, INK, 1.4)
    for v, big in pts:
        step = ticks[1] - ticks[0]
        q = min(ticks, key=lambda t: abs(t - v))
        o.append(f'<circle cx="{sx(v):.1f}" cy="{LY - 26}" r="{6 if big else 4.5}" fill="{RED if big else BLUE}"/>')
        o.append(f'<line x1="{sx(v):.1f}" y1="{LY - 20}" x2="{sx(q):.1f}" y2="{LY - 9}" stroke="{snap_col}" stroke-width="1.3"/>')
    T(o, LX, LY + 26, f"{lo:g}", 11.5, MUTED, 400, "middle")
    T(o, RX, LY + 26, f"{hi:g}", 11.5, MUTED, 400, "middle")
    T(o, sx(0), LY + 26, "0", 11.5, MUTED, 400, "middle")
    return y + 124


small = [0.12, -0.31, 0.05, 0.20, -0.08, 0.27]      # 和 quantize.py 第 ② 部分用的是同一组数
y = 96
y = panel(o, y, "① 一组数，档位均匀铺在它们的范围里", "蓝点是原来的数，竖线是 15 个档位：每个数挑最近的一档，误差都很小",
          -0.31, 0.31, [(v, False) for v in small], [k * 0.31 / 7 for k in range(-7, 8)], BLUE)
y = panel(o, y, "② 混进一个特别大的数（红点），档位被撑开", "档位隔得太开，0.12、0.05、0.20、−0.08 全挑到了 0 那一档",
          -3.0, 3.0, [(v, False) for v in small if v != 0.27] + [(3.0, True)], [k * 3.0 / 7 for k in range(-7, 8)], RED)
box(o, 40, y, 560, 104, "#e8f5ec", GREEN, 1.4)
T(o, 56, y + 28, "③ 解决办法：分组", 15, GREEN, 700)
T(o, 56, y + 54, "每 32 个数一组，每组按自己的范围铺档位。特别大的数只影响它自己那一组", 13)
T(o, 56, y + 80, "代价：每组多存一个「每档多少」，4 位量化平均每个数约占 4.5 位", 13)
save("14-levels", y + 126, o)

