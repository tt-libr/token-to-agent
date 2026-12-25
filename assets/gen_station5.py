"""第 5 站小结的总图：python3 assets/gen_station5.py

左：22–26 篇一层层加上去；右：贯穿全站的原则。
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
F = 'font-family="PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, sans-serif"'
BLUE, AMBER, GREEN, RED, PURPLE = "#3b6fd8", "#c97a12", "#2a8a3e", "#cf4a42", "#7048c8"
INK, GRAY, LINE = "#1f2328", "#57606a", "#d0d7de"
TINT = {BLUE: "#eaf1fd", AMBER: "#fff6e5", GREEN: "#e8f5ec", RED: "#fdecea", PURPLE: "#f1ecfb"}
DEFS = ('<defs><marker id="ag" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="11" markerHeight="11" '
        f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{GRAY}"/></marker></defs>')


def render(name, W, H, o):
    svg = HERE / f"{name}.svg"
    svg.write_text("\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {F}>', DEFS,
                              f'<rect width="{W}" height="{H}" rx="16" fill="#ffffff"/>'] + o + ["</svg>"]), encoding="utf-8")
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={W},{H}", f"--screenshot={HERE / (name + '.png')}", svg.as_uri()],
                   check=True, capture_output=True)


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start"):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def box(o, x, y, w, h, fill="#ffffff", stroke=LINE, sw=1.0, rx=10):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def tag(o, x, y, s, color):
    w = 14 + len(s) * 8.5
    o.append(f'<rect x="{x - w}" y="{y - 15}" width="{w}" height="22" rx="11" fill="{color}"/>')
    T(o, x - w / 2, y + 1, s, 12, "#ffffff", 700, "middle")


def down(o, x, y1, y2):
    o.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2 - 2}" stroke="{GRAY}" stroke-width="2" marker-end="url(#ag)"/>')


o, W = [], 1000
T(o, W / 2, 50, "第 5 站：Agent 工程，一张图看懂", 30, INK, 700, "middle")
T(o, W / 2, 82, "左边：书店助手从自己转起来，到办得稳、量得出　右边：贯穿全站的原则", 15, GRAY, 400, "middle")

L, LW, CX = 40, 560, 320
T(o, L, 122, "一层层加上去", 15, BLUE, 700)
layers = [(BLUE, "① 转起来：Agent 循环", "调模型 → 程序办工具 → 申请单和结果拼回前文 → 再调模型",
           "程序设闸：最多几圈、重复就停；改数据先停下问顾客", "22"),
          (AMBER, "② 先问该不该让它转", "路线能写死 → 工作流；要几步、走哪条得看结果 → 才交给 Agent",
           "五种模式：串行、分流、并行、主管派活、写完再审", "23"),
          (PURPLE, "③ 管好前文：记忆", "最近几轮留原文，较早的压摘要，要点单独存在最前面",
           "跨对话的存在外面，用时取回；覆盖、追加、现查分清", "24"),
          (GREEN, "④ 准备好工位：Harness", "规则文件给地图，状态文件记进度，开工前报一遍现状",
           "等顾客确认：存好进度先停下，回了由程序接着办", "25"),
          (RED, "⑤ 量一量：评估", "程序查最终状态打分；每个任务跑好几遍，看 pass^k",
           "题目来自真实翻车；改一处，全部重跑", "26")]
y = 134
for i, (color, head, l1, l2, art) in enumerate(layers):
    if i:
        down(o, CX, y, y + 20)
        y += 20
    box(o, L, y, LW, 96, TINT[color], color, 1.8)
    o.append(f'<rect x="{L}" y="{y}" width="6" height="96" rx="3" fill="{color}"/>')
    T(o, L + 22, y + 30, head, 17, INK, 700)
    tag(o, L + LW - 14, y + 26, art, color)
    T(o, L + 22, y + 58, l1, 14, INK)
    T(o, L + 22, y + 82, l2, 13.5, GRAY)
    y += 96
left_bottom = y

R, RW = 630, 330
T(o, R, 122, "贯穿全站的原则", 15, GREEN, 700)
rules = [("能写死的就写死", "确定的交给程序，拿不准的交给模型，", "改数据的交给人"),
         ("状态由程序记", "办到哪一步、回复了谁，", "程序本来就知道，别让模型记"),
         ("规则写在代码里是保证", "写在提示词里，", "只是这次对了"),
         ("撞到闸就如实交代", "没办成就说没办成，", "不能假装办完了"),
         ("跑一遍全对不算数", "每次都不一样，", "要看每次都对的比例")]
y = 134
for head, a, b in rules:
    box(o, R, y, RW, 74, "#ffffff", LINE, 1.2)
    o.append(f'<rect x="{R}" y="{y}" width="6" height="74" rx="3" fill="{GREEN}"/>')
    T(o, R + 22, y + 26, head, 15.5, INK, 700)
    T(o, R + 22, y + 48, a, 13, GRAY)
    T(o, R + 22, y + 66, b, 13, GRAY)
    y += 82
h = left_bottom - y
box(o, R, y, RW, h, "#ffffff", INK, 1.5)
T(o, R + 20, y + 30, "一句话", 16, INK, 700)
for i, ln in enumerate(["模型只管想下一步；", "路线能定由程序定，状态由程序记，", "改数据的事由人拍板，", "靠不靠谱，跑多遍再说。"]):
    T(o, R + 20, y + 56 + i * 22, ln, 13.5, INK)
render("station5-summary", W, left_bottom + 30, o)
print("ok")
