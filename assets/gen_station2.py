"""第 2 站小结的总图：python3 assets/gen_station2.py

左右两栏串起 09–14 篇；基座模型的例子来自 09 篇的真实结果。
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
F = 'font-family="PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, sans-serif"'
BLUE, AMBER, GREEN, RED, TEAL, PURPLE = "#3b6fd8", "#c97a12", "#2a8a3e", "#cf4a42", "#0f8f80", "#7048c8"
INK, GRAY, MUTED, LINE = "#1f2328", "#57606a", "#8b949e", "#d0d7de"
W = 1000
DEFS = "<defs>" + "".join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="11" markerHeight="11" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
    for k, c in [("ag", GRAY)]) + "</defs>"
o = []


def T(x, y, s, size=14, color=INK, weight=400, anchor="start"):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>')


def box(x, y, w, h, fill="#f6f8fa", stroke=LINE, sw=1, rx=10):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def tag(x, y, s, color):
    w = 14 + len(s) * 9
    o.append(f'<rect x="{x - w}" y="{y - 15}" width="{w}" height="22" rx="11" fill="{color}"/>')
    T(x - w / 2, y + 1, s, 12, "#ffffff", 700, "middle")


def card(x, y, w, h, color, bg, head, lines, art=None):
    box(x, y, w, h, bg, color, 1.8)
    o.append(f'<rect x="{x}" y="{y}" width="6" height="{h}" rx="3" fill="{color}"/>')
    T(x + 20, y + 28, head, 16, INK, 700)
    if art:
        tag(x + w - 12, y + 24, art, color)
    for i, ln in enumerate(lines):
        T(x + 20, y + 54 + i * 23, ln, 13.5, INK if i == 0 else GRAY)


def down(x, y1, y2):
    o.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2 - 2}" stroke="{GRAY}" stroke-width="2" marker-end="url(#ag)"/>')


T(W / 2, 50, "第 2 站：大模型怎么练成助手，一张图看懂", 30, INK, 700, "middle")
T(W / 2, 82, "左边：练什么，一步步从接话变成助手　右边：改哪些参数、怎么装进自己的电脑", 15, GRAY, 400, "middle")

# ---------- 左列：练什么 ----------
L, LW, CX = 40, 560, 320
T(L, 122, "练什么：从接话到助手", 15, BLUE, 700)
card(L, 134, LW, 84, GRAY, "#f6f8fa", "基座模型：只会接话", [
    "预训练读遍互联网，学会了知识，但只会往下续写",
    "问「有没有像《三体》这样的科幻小说？」，它写成一段介绍"], "第 1 站")
down(CX, 218, 238)
card(L, 238, LW, 108, BLUE, "#eaf1fd", "① SFT：照着标准回答学", [
    "数据：问题 + 标准回答，套进对话模板",
    "只有回答部分算损失；几万条就够，教的是「怎么说」",
    "来源：人写，或让强模型合成（蒸馏）；答完会停"], "09")
down(CX, 346, 366)
box(L, 366, LW, 300, "#fff6e5", AMBER, 1.8)
o.append(f'<rect x="{L}" y="366" width="6" height="300" rx="3" fill="{AMBER}"/>')
T(L + 20, 394, "② 学会「哪个回答更好」", 16, INK, 700)
tag(L + LW - 12, 390, "10–12", AMBER)
T(L + 20, 418, "「更好」写不成标准答案，但人能比较：A 比 B 好", 13.5, INK)
subs = [("RLHF（PPO）", "10", ["人比较 → 训练奖励模型 → 模型自己写、打分、按分数改",
                               "KL 绳子拴住不许跑偏；要开 4 个模型"]),
        ("DPO", "11", ["不要奖励模型：直接用「A 比 B 好」训练",
                       "倍数当分数；只管拉开差距，好回答不一定涨"]),
        ("GRPO", "12", ["不要价值模型：一道题写一组，和平均分比",
                        "能核对答案就用程序判分；DeepSeek-R1 靠它学会先想再答"])]
y = 432
for name, art, lines in subs:
    box(L + 20, y, LW - 40, 70, "#ffffff", LINE, 1, 8)
    T(L + 36, y + 24, name, 14, AMBER, 700)
    T(L + LW - 34, y + 24, f"{art} 篇", 12, MUTED, 400, "end")
    for i, ln in enumerate(lines):
        T(L + 36, y + 44 + i * 19, ln, 12.5, INK if i == 0 else GRAY)
    y += 76
down(CX, 666, 686)
box(L, 686, LW, 44, "#ffffff", INK, 1.5)
T(L + 20, 714, "结果：指令模型，会回答、懂规矩；推理模型还会先想再答", 14, INK, 700)

# ---------- 右列：改哪些参数、怎么装进电脑 ----------
R, RW = 630, 330
T(R, 122, "怎么练得起、跑得动", 15, GREEN, 700)
card(R, 134, RW, 200, GREEN, "#e8f5ec", "LoRA：只练一小块", [
    "原参数冻住，只练一份「调价单」",
    "调价 = 涨幅 × 倍数，16 个数 8 个就能记",
    "练 7B：全量 112 GB → LoRA 约 14 GB",
    "练完可合并；一个模型配多份调价单",
    "适合换说话方式，不适合灌新知识",
    "QLoRA = 量化 + LoRA，16 GB 显卡就够"], "13")
card(R, 350, RW, 200, PURPLE, "#f1ecfb", "量化：存得更粗", [
    "大小 = 参数个数 × 每个数占几个字节",
    "4 位 = 16 个档位，每个数挑最近一档",
    "每 32 个数一组，不被个别大数拖累",
    "8 位几乎无损，4 位是首选",
    "3 位以下突然变笨，模型越小越明显",
    "内存一样：大模型压一压，胜过小模型"], "14")
box(R, 566, RW, 164, "#ffffff", RED, 1.5)
o.append(f'<rect x="{R}" y="566" width="6" height="164" rx="3" fill="{RED}"/>')
T(R + 20, 594, "贯穿这一站的三句话", 16, INK, 700)
for i, ln in enumerate(["• 每种训练都是前向、损失、反向、改参数，",
                        "　变的只是损失怎么算、改哪些参数",
                        "• 数据里有什么规律，模型就学什么",
                        "• 奖励模型只学得到标注员判断得出的东西"]):
    T(R + 20, 622 + i * 25, ln, 13.5, INK if ln.startswith("•") else INK)

H = 760
svg = HERE / "station2-summary.svg"
svg.write_text("\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {F}>', DEFS,
                          f'<rect width="{W}" height="{H}" rx="16" fill="#ffffff"/>'] + o + ["</svg>"]), encoding="utf-8")
subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},{H}", f"--screenshot={HERE / 'station2-summary.png'}", svg.as_uri()],
               check=True, capture_output=True)
