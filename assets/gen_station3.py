"""第 3 站小结的两张图：python3 assets/gen_station3.py

一张总图串起 15–18 篇，一张决策图给出"先试什么、再试什么"的顺序，例子是书店助手。
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
F = 'font-family="PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, sans-serif"'
BLUE, AMBER, GREEN, RED, PURPLE = "#3b6fd8", "#c97a12", "#2a8a3e", "#cf4a42", "#7048c8"
INK, GRAY, MUTED, LINE = "#1f2328", "#57606a", "#8b949e", "#d0d7de"
TINT = {BLUE: "#eaf1fd", AMBER: "#fff6e5", GREEN: "#e8f5ec", RED: "#fdecea", PURPLE: "#f1ecfb", GRAY: "#f6f8fa"}
DEFS = "<defs>" + "".join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="11" markerHeight="11" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
    for k, c in [("ag", GRAY), ("an", GREEN)]) + "</defs>"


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


def box(o, x, y, w, h, fill="#f6f8fa", stroke=LINE, sw=1.0, rx=10):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def tag(o, x, y, s, color):
    w = 14 + len(s) * 8.5
    o.append(f'<rect x="{x - w}" y="{y - 15}" width="{w}" height="22" rx="11" fill="{color}"/>')
    T(o, x - w / 2, y + 1, s, 12, "#ffffff", 700, "middle")


def down(o, x, y1, y2):
    o.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2 - 2}" stroke="{GRAY}" stroke-width="2" marker-end="url(#ag)"/>')


# ========== 图 1：总图 ==========
o, W = [], 1000
T(o, W / 2, 50, "第 3 站：让模型按要求干活，一张图看懂", 30, INK, 700, "middle")
T(o, W / 2, 82, "左边：一个提问从进来到回复的全过程　右边：出了问题该动哪里", 15, GRAY, 400, "middle")

L, LW, CX = 40, 560, 320
T(o, L, 122, "一个提问的全过程", 15, BLUE, 700)
box(o, L, 134, LW, 44, "#ffffff", INK, 1.5)
T(o, L + 20, 162, "顾客：周一下午去店里，能买到《三体》吗？", 14, INK, 700)
steps = [(BLUE, "① 查询改写", "拆成「周一下午营业吗」「《三体》有没有货」", "18"),
         (BLUE, "② 检索", "混合检索（按意思 + 按字面）→ 重排 → 取前 3 块，过门槛", "17·18"),
         (BLUE, "③ 拼前文", "系统提示词 + 编好号的资料 + 顾客的问题，全是文字", "15·17"),
         (GREEN, "④ 模型往下写", "照着前文一个字一个字地猜；温度只管怎么抽签", "15"),
         (AMBER, "⑤ 程序把关", "要 JSON 就校验、重试、约束解码；核对出处；没资料就直说", "16·17")]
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
T(o, L + 20, y + 28, "回复：周一店休，不能进店买书。《三体》店里有 3 本，23 元。", 14, INK, 700)
left_bottom = y + 44

R, RW = 630, 330
T(o, R, 122, "出了问题，该动哪里", 15, GREEN, 700)
layers = [(BLUE, "① 前文", ["缺资料、要求没说清", "写清楚 prompt、few-shot、RAG", "改一段文字就生效"], "15·17·18"),
          (AMBER, "② 外面的程序", ["格式不稳、硬信息、权限", "结构化输出、校验、门槛、工具", "写代码，不碰模型"], "16"),
          (PURPLE, "③ 模型本身", ["本事不够、说话方式学不像", "换更强的模型；最后才微调", "最慢最贵"], "第 2 站")]
y = 134
for color, head, lines, art in layers:
    box(o, R, y, RW, 100, TINT[color], color, 1.8)
    o.append(f'<rect x="{R}" y="{y}" width="6" height="100" rx="3" fill="{color}"/>')
    T(o, R + 22, y + 28, head, 16, INK, 700)
    tag(o, R + RW - 12, y + 24, art, color)
    for i, ln in enumerate(lines):
        T(o, R + 22, y + 52 + i * 19, ln, 13.5, INK if i == 0 else GRAY)
    y += 110
box(o, R, y, RW, 64, "#ffffff", INK, 1.5)
T(o, R + 20, y + 26, "先诊断：把需要的资料手动贴进去", 14, INK, 700)
T(o, R + 20, y + 49, "答对了是缺资料；还不对，是要求或本事", 13, GRAY)
y += 74
h = left_bottom - y
box(o, R, y, RW, h, "#ffffff", RED, 1.5)
o.append(f'<rect x="{R}" y="{y}" width="6" height="{h}" rx="3" fill="{RED}"/>')
T(o, R + 20, y + 30, "贯穿这一站的三句话", 16, INK, 700)
for i, ln in enumerate(["• 模型只会看着前文猜下一个字", "• 把对的东西放进前文，在外面用程序把关",
                        "• 先诊断，从便宜的试起，用测试题量"]):
    T(o, R + 20, y + 62 + i * 26, ln, 13.5, INK)
render("station3-summary", W, left_bottom + 30, o)

# ========== 图 2：决策图 ==========
o, W = [], 640
T(o, W / 2, 44, "书店助手答错了，该用哪一招", 26, INK, 700, "middle")
T(o, W / 2, 72, "先看错在哪，再对症下药", 15, GRAY, 400, "middle")
o.append(f'<rect x="40" y="96" width="300" height="40" rx="20" fill="#ffffff" stroke="{INK}" stroke-width="1.5"/>')
T(o, 190, 121, "先把答错的例子拿出来看", 14, INK, 700, "middle")
qs = [("格式不对，程序用不了？", ["结构化输出、校验重试、", "约束解码（16 篇）"]),
      ("要查实时数据，或者要办事？", ["工具调用（第 4 站）"]),
      ("把需要的资料手动贴进去，", ["缺资料：少就写进系统提示词，", "多就用 RAG；用了 RAG 就查检索", "（17、18 篇）"]),
      ("把要求写清楚、给几个例子，", ["改 prompt、加 few-shot", "（15 篇）"]),
      ("换最强的模型，能做好吗？", ["用强模型或推理模型；嫌贵再", "换小模型、分流、蒸馏（09、12 篇）"])]
q2 = {2: "能答对吗？", 3: "能答对吗？"}
y = 136
for i, (q, ans) in enumerate(qs):
    down(o, 190, y, y + 22)
    if i:
        T(o, 200, y + 16, "否", 12, RED, 700)
    y += 22
    box(o, 40, y, 300, 60, "#f6f8fa", BLUE, 1.5)
    if i in q2:
        T(o, 56, y + 26, q, 13.5, INK, 700)
        T(o, 56, y + 46, q2[i], 13.5, INK, 700)
    else:
        T(o, 56, y + 36, q, 13.5, INK, 700)
    o.append(f'<line x1="342" y1="{y + 30}" x2="370" y2="{y + 30}" stroke="{GREEN}" stroke-width="2" marker-end="url(#an)"/>')
    T(o, 354, y + 22, "是", 12, GREEN, 700, "middle")
    box(o, 374, y, 226, 60, TINT[GREEN], GREEN, 1.3)
    y0 = y + 33 - (len(ans) - 1) * 9
    for k, a in enumerate(ans):
        T(o, 386, y0 + k * 18, a, 12, INK)
    y += 60
down(o, 190, y, y + 22)
T(o, 200, y + 16, "否", 12, RED, 700)
y += 22
box(o, 40, y, 300, 44, TINT[RED], RED, 1.5)
T(o, 56, y + 28, "任务本身太难：拆成几步，或者重新设计", 13, RED, 700)
y += 64
box(o, 40, y, 560, 74, TINT[AMBER], AMBER, 1.5, 12)
T(o, 58, y + 29, "不管走到哪一步，这两条始终要有：", 14, AMBER, 700)
T(o, 58, y + 55, "价格、库存这类硬信息由程序填；预订、退款这类操作的权限和确认写进代码", 12.5, INK)
render("station3-decision", W, y + 98, o)
