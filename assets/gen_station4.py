"""第 4 站小结的总图：python3 assets/gen_station4.py

左：一次工具调用的全过程（书店助手查预订 Y0012，数据来自 19、21 篇的真实输出）；右：要守的规矩。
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
T(o, W / 2, 50, "第 4 站：让模型用上工具，一张图看懂", 30, INK, 700, "middle")
T(o, W / 2, 82, "左边：一次工具调用从提问到回复的全过程　右边：设计、把关、接入时要守的规矩", 15, GRAY, 400, "middle")

L, LW, CX = 40, 560, 320
T(o, L, 122, "一次工具调用的全过程", 15, BLUE, 700)
box(o, L, 134, LW, 44, "#ffffff", INK, 1.5)
T(o, L + 20, 162, "顾客：我订的《流浪地球》到了吗？预订号 Y0012", 14, INK, 700)
steps = [(AMBER, "① Host 启动 Server，问 tools/list", "汇成一张工具清单，名字前加 Server 名：bookstore__…", "21"),
         (GREEN, "② 清单交给模型，第一次请求", "名字、描述、参数全是写给模型看的 prompt", "19·20"),
         (PURPLE, "③ 模型写申请单", "bookstore__get_reservation(Y0012)；finish_reason = tool_calls", "19"),
         (BLUE, "④ 程序检查，Host 发 tools/call", "参数对不对、是不是这位顾客的；改数据先确认", "19·21"),
         (GREEN, "⑤ 结果拼回前文，第二次请求", "整段对话一起发回去：模型没有记忆", "19·20")]
y = 178
for color, head, sub, art in steps:
    down(o, CX, y, y + 20)
    y += 20
    box(o, L, y, LW, 66, TINT[color], color, 1.8)
    o.append(f'<rect x="{L}" y="{y}" width="6" height="66" rx="3" fill="{color}"/>')
    T(o, L + 22, y + 27, head, 16, INK, 700)
    tag(o, L + LW - 14, y + 24, art, color)
    T(o, L + 22, y + 52, sub, 13.5, GRAY)
    y += 66
down(o, CX, y, y + 20)
y += 20
box(o, L, y, LW, 44, "#ffffff", INK, 1.5)
T(o, L + 20, y + 28, "回复：到了。《流浪地球》12月23日到店，为您保留到12月30日。", 14, INK, 700)
left_bottom = y + 44

R, RW = 630, 330
T(o, R, 122, "要守的规矩", 15, GREEN, 700)
panels = [(GREEN, "设计工具", "20", ["名字：动词 + 对象", "描述：做什么、什么时候用、", "　　　不做什么、有什么限制",
                                       "参数：从对话里拿得到；能选就别写", "错误：写清发生了什么、下一步"]),
          (BLUE, "程序把关", "19", ["申请单是字符串，先解析再检查", "顾客是谁由程序定，不让模型填",
                                    "改数据先确认；权限写死在代码里"]),
          (RED, "接入 MCP Server", "21", ["本地 Server = 你电脑上的一个程序", "工具说明也会藏坏话（工具投毒）",
                                           "只装信得过的，只给最小的权限"])]
y = 134
for color, head, art, lines in panels:
    h = 46 + len(lines) * 22
    box(o, R, y, RW, h, TINT[color], color, 1.8)
    o.append(f'<rect x="{R}" y="{y}" width="6" height="{h}" rx="3" fill="{color}"/>')
    T(o, R + 22, y + 28, head, 16, INK, 700)
    tag(o, R + RW - 12, y + 24, art, color)
    for i, ln in enumerate(lines):
        T(o, R + 22, y + 54 + i * 22, ln, 13.5, INK if i == 0 else GRAY)
    y += h + 12
h = left_bottom - y
box(o, R, y, RW, h, "#ffffff", INK, 1.5)
T(o, R + 20, y + 30, "一句话", 16, INK, 700)
for i, ln in enumerate(["模型只写申请单，动手的是程序；", "说明写给模型看，它看不到你的代码；", "MCP 让工具写一次，哪个应用都能接。"]):
    T(o, R + 20, y + 58 + i * 24, ln, 13.5, INK)
render("station4-summary", W, left_bottom + 30, o)
print("ok")
