"""生成 03 篇的查表图：python3 assets/gen03.py

编号和数字取自 code/03-embedding/lookup_table.py 的真实输出（Qwen2.5-0.5B-Instruct）。
SVG 用本机 Chrome 无头模式按 2 倍分辨率截成 PNG。
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

F = 'font-family="PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, sans-serif"'
BLUE, INK, GRAY, LINE = "#3b6fd8", "#1f2328", "#57606a", "#d0d7de"
DEFS = f'''<defs>
<marker id="ab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>
<marker id="ag" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{GRAY}"/></marker>
</defs>'''


def save(name, h, body):
    svg_path = HERE / f"{name}.svg"
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{h}" viewBox="0 0 640 {h}" {F}>', DEFS,
           f'<rect width="640" height="{h}" rx="16" fill="#ffffff"/>'] + body + ['</svg>']
    svg_path.write_text("\n".join(svg), encoding="utf-8")
    # Chrome 截图时窗口高度要和 SVG 一致，否则底部会多出空白或被裁掉
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size=640,{h}", f"--screenshot={HERE / (name + '.png')}", svg_path.as_uri()],
                   check=True, capture_output=True)


def text(o, x, y, s, size=15, color=INK, weight=400, anchor="start"):
    o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def arrow_down(o, y1, y2, label=None):
    o.append(f'<line x1="320" y1="{y1}" x2="320" y2="{y2}" stroke="{GRAY}" stroke-width="2" marker-end="url(#ag)"/>')
    if label:
        text(o, 334, (y1 + y2) / 2 + 5, label, 13, GRAY)


# ========== 大模型的第一步：按编号查 embedding 表 ==========
o = []
text(o, 320, 44, "大模型的第一步：按编号查 embedding 表", 26, INK, 700, "middle")
text(o, 320, 72, "以开源模型 Qwen2.5-0.5B 为例：151936 行，每行 896 个数", 15, GRAY, anchor="middle")

text(o, 320, 116, "「有没有像《三体》这样的科幻小说？」", 20, INK, 700, "middle")
arrow_down(o, 128, 158, "分词：切成 10 个 token，每个换成一个编号")

# 10 个 token，取进表里展示的三个用蓝色标出
tokens = [("有没有", 104710), ("像", 65101), ("《", 26940), ("三", 44991), ("体", 31914),
          ("》", 25067), ("这样的", 101893), ("科幻", 110000), ("小说", 104032), ("？", 11319)]
shown = {44991, 31914, 110000}
CW, CX0, CY = 58, 21, 166
for i, (tok, idv) in enumerate(tokens):
    x = CX0 + i * (CW + 2)
    hl = idv in shown
    o.append(f'<rect x="{x}" y="{CY}" width="{CW}" height="50" rx="6" fill="{"#dce6fa" if hl else "#ffffff"}" '
             f'stroke="{BLUE if hl else LINE}" stroke-width="{2 if hl else 1.2}"/>')
    text(o, x + CW / 2, CY + 21, tok, 14, INK, 700, "middle")
    text(o, x + CW / 2, CY + 40, idv, 11, BLUE if hl else GRAY, 700 if hl else 400, "middle")

arrow_down(o, 226, 264, "按编号，去表里取出对应的那一行")

# embedding 表：只画出蓝色三个 token 所在的行，其余用省略号
TX, TY, TW, RH, IDW = 70, 312, 500, 30, 150
rows = [("0", False, ""), ("⋮", None, ""),
        ("31914 · 体", True, "[-0.0095, 0.0084, 0.0125, …]"), ("⋮", None, ""),
        ("44991 · 三", True, "[-0.0113, -0.0058, 0.0276, …]"), ("⋮", None, ""),
        ("110000 · 科幻", True, "[0.0068, 0.0142, 0.0118, …]"), ("⋮", None, ""),
        ("151935", False, "")]
text(o, TX + TW / 2, TY - 12, "embedding 表（每个 token 一行）", 14, INK, 700, "middle")
o.append(f'<rect x="{TX}" y="{TY}" width="{TW}" height="{len(rows) * RH}" rx="6" fill="#f6f8fa" stroke="{LINE}"/>')
for i, (label, hl, vals) in enumerate(rows):
    ry = TY + i * RH
    if hl is None:
        text(o, TX + IDW / 2, ry + 21, label, 14, GRAY, anchor="middle")
        continue
    if hl:
        o.append(f'<rect x="{TX}" y="{ry}" width="{TW}" height="{RH}" fill="#dce6fa" stroke="{BLUE}" stroke-width="2"/>')
    text(o, TX + IDW / 2, ry + 20, label, 13, INK if hl else GRAY, 700 if hl else 400, "middle")
    text(o, TX + IDW + 14, ry + 20, vals or "[ …… 896 个数 …… ]", 13, INK if hl else GRAY, 700 if hl else 400)
o.append(f'<line x1="{TX + IDW}" y1="{TY}" x2="{TX + IDW}" y2="{TY + len(rows) * RH}" stroke="{LINE}"/>')

y = TY + len(rows) * RH + 24
text(o, 320, y, "取一行就像数组按下标取值：table[44991]，没有任何计算", 13, GRAY, anchor="middle")
arrow_down(o, y + 10, y + 38)
y += 44
o.append(f'<rect x="110" y="{y}" width="420" height="48" rx="8" fill="#eaf1fd" stroke="{BLUE}" stroke-width="1.5"/>')
text(o, 320, y + 30, "10 个 token → 10 行，每行 896 个数 → 交给后面的层", 15, INK, 700, "middle")
y += 76
text(o, 320, y, "896 是设计模型时定的（隐藏维度）；表里的数是训练出来的，用的时候只查不改", 13, GRAY, anchor="middle")
save("03-embedding-table", y + 26, o)
print("ok")
