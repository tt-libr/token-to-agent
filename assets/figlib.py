"""本专题配图的共用工具：统一配色、字体、画布宽度，以及 SVG → PNG。

所有图都是 640 宽的 SVG，再用本机 Chrome 无头模式按 2 倍分辨率截成 PNG（1280 宽）。
用 Chrome 而不是 cairosvg 之类的库：中文字体和 macOS 上看到的完全一致，也不用装额外的包。
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W = 640

FONT = 'font-family="PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, sans-serif"'
# BLUE、AMBER 两色作为图表的两个系列时，已用 dataviz 的校验脚本验证过色盲可分辨、对白底对比度足够
BLUE, AMBER, GREEN, RED, PURPLE = "#3b6fd8", "#c97a12", "#2a8a3e", "#cf4a42", "#7a4fc9"
INK, GRAY, LINE, SOFT = "#1f2328", "#57606a", "#d0d7de", "#f6f8fa"
TINT = {BLUE: "#eaf1fd", AMBER: "#fff6e5", GREEN: "#e8f5ec", RED: "#fdecea", PURPLE: "#f1ecfb", GRAY: SOFT}

DEFS = "<defs>" + "".join(
    f'<marker id="a{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker>'
    for name, color in [("b", BLUE), ("g", GRAY), ("n", GREEN), ("p", PURPLE)]) + "</defs>"


def save(name, h, body):
    svg_path = HERE / f"{name}.svg"
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" {FONT}>', DEFS,
           f'<rect width="{W}" height="{h}" rx="16" fill="#ffffff"/>'] + body + ["</svg>"]
    svg_path.write_text("\n".join(svg), encoding="utf-8")
    # 窗口高度必须和 SVG 一致，否则底部会多出空白或被裁掉
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={W},{h}", f"--screenshot={HERE / (name + '.png')}", svg_path.as_uri()],
                   check=True, capture_output=True)


def text(o, x, y, s, size=15, color=INK, weight=400, anchor="start"):
    o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def title(o, t, sub=None):
    text(o, W / 2, 44, t, 26, INK, 700, "middle")
    if sub:
        text(o, W / 2, 72, sub, 15, GRAY, anchor="middle")


def box(o, x, y, w, h, color=BLUE, fill=None, rx=10, dash=False):
    d = ' stroke-dasharray="6 4"' if dash else ""
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill or TINT[color]}" '
             f'stroke="{color}" stroke-width="1.5"{d}/>')


def arrow(o, x1, y1, x2, y2, color="g", width=2):
    stroke = {"b": BLUE, "g": GRAY, "n": GREEN, "p": PURPLE}[color]
    o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{width}" marker-end="url(#a{color})"/>')
