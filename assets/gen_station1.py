"""第 1 站小结的总图：python3 assets/gen_station1.py

例子是书店的问题，数字是 Qwen2.5-0.5B 的真实值（03 篇的分词与编号、07 篇的形状、08 篇的缓存）。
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
    for k, c in [("ag", GRAY), ("ar", RED)]) + "</defs>"
o = []


def T(x, y, s, size=14, color=INK, weight=400, anchor="start"):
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


T(W / 2, 50, "第 1 站：大模型的本质，一张图看懂", 30, INK, 700, "middle")
T(W / 2, 82, "左边：模型写出一个 token 的完整流程　右边：它是怎么练出来的、学到了什么", 15, GRAY, 400, "middle")

# ---------- 左列：写出一个字 ----------
L, LW, CX = 40, 560, 320
T(L, 122, "写出一个 token（推理阶段）", 15, BLUE, 700)
box(L, 134, LW, 40, "#ffffff", INK, 1.5)
T(L + 20, 160, "输入：有没有像《三体》这样的科幻小说？", 14, INK, 700)
down(CX, 174, 192)
card(L, 192, LW, 84, GRAY, "#f6f8fa", "① 分词：文字 → token → 编号", [
    "[有没有] [像] [《] [三] [体] … → 10 个 token，编号 104710、65101 …",
    "BPE：编字典时反复合并最常见的一对；字节级 BPE，什么字都能切"], "02")
down(CX, 276, 294)
card(L, 294, LW, 84, TEAL, "#e6f4f2", "② 查 embedding 表：编号 → 向量", [
    "每个编号取出一行，896 个数；意思越近，向量越近（余弦相似度）",
    "位置：GPT-2 加位置表（绝对位置编码）；RoPE 在注意力里按位置转 Q、K"], "03 06")
down(CX, 378, 396)
# Transformer 块
by = 396
for k in (2, 1):
    box(L + 8 * k, by + 8 * k, LW, 232, "#ffffff", LINE, 1)
box(L, by, LW, 232, "#eaf1fd", BLUE, 2)
o.append(f'<rect x="{L}" y="{by}" width="6" height="232" rx="3" fill="{BLUE}"/>')
T(L + 20, by + 28, "③ Transformer 块 × 24 层", 16, INK, 700)
tag(L + LW - 12, by + 24, "05 06 07", BLUE)
box(L + 20, by + 42, LW - 40, 100, "#ffffff", LINE, 1, 8)
T(L + 36, by + 66, "多头注意力：开会，每个 token 回头看前面的 token", 14, INK, 700)
T(L + 36, by + 89, "Q 和每个 K 做点积打分 → softmax 换成百分比 → 加权求和 V", 13, GRAY)
T(L + 36, by + 110, "因果遮罩：只看自己和前面；多头：每层 14 个头各找各的", 13, GRAY)
T(L + 36, by + 131, "同一层所有位置可以并行：依赖的是上一层备齐的结果", 13, GRAY)
box(L + 20, by + 152, LW - 40, 50, "#ffffff", LINE, 1, 8)
T(L + 36, by + 176, "前馈网络：回工位，每个 token 自己消化", 14, INK, 700)
T(L + 36, by + 195, "展开 → 激活函数 → 收回（896 → 4864 → 896），知识大量存在这里", 13, GRAY)
T(L + 20, by + 222, "每一步外面都包着「归一化 + 残差」：几十层才叠得起来、训练得动", 13, BLUE)
down(CX, by + 248, by + 266)
card(L, by + 266, LW, 84, GREEN, "#e8f5ec", "④ 输出层：向量 → 可能性表", [
    "最后一个位置的向量 × 输出表（就是 embedding 表）→ logits → softmax",
    "打分范围是整个词表，没在上下文里出现过的词也能选"], "07")
down(CX, by + 350, by + 368)
oy = by + 368
card(L, oy, LW, 84, AMBER, "#fff6e5", "⑤ 挑一个 token，接到后面，再来一轮", [
    "贪心解码或按可能性采样；这种往下写的方式叫自回归",
    "挑中〔结束〕或写满 max_tokens 就停"], "01")
o.append(f'<path d="M{L},{oy + 42} H{L - 22} V154 H{L - 2}" fill="none" stroke="{GRAY}" stroke-width="2" stroke-dasharray="6 5" marker-end="url(#ag)"/>')
ky = oy + 104
card(L, ky, LW, 108, PURPLE, "#f1ecfa", "⑥ 加速：KV 缓存", [
    "前面的 token 不会被后面改，每层、每个位置的 K、V 存起来复用",
    "Prefill：读输入，同一层所有位置并行；Decode：一个一个往下写",
    "代价是显存：Llama 2 7B 读 3.2 万个 token，缓存要 16 GB"], "08")

# ---------- 右列：怎么练出来的 ----------
R, RW = 630, 330
T(R, 122, "它是怎么练出来的（训练阶段）", 15, RED, 700)
box(R, 134, RW, 312, "#fdeceb", RED, 1.8)
o.append(f'<rect x="{R}" y="134" width="6" height="312" rx="3" fill="{RED}"/>')
T(R + 20, 162, "训练的一步", 16, INK, 700)
tag(R + RW - 12, 158, "04", RED)
steps = [("① 前向传播", "做题：就是左边那套流程"),
         ("② 损失", "判卷：交叉熵 −ln(正确答案的可能性)"),
         ("③ 反向传播", "追责：链式法则，只算梯度"),
         ("④ 优化器", "修改：新值 = 旧值 − 学习率 × 梯度")]
for i, (h, d) in enumerate(steps):
    yy = 180 + i * 52
    box(R + 20, yy, RW - 40, 44, "#ffffff", LINE, 1, 8)
    T(R + 34, yy + 19, h, 13.5, INK, 700)
    T(R + 34, yy + 37, d, 12.5, GRAY)
o.append(f'<path d="M{R + RW - 20},{180 + 3 * 52 + 22} H{R + RW - 8} V{202} H{R + RW - 18}" fill="none" stroke="{RED}" stroke-width="1.8" marker-end="url(#ar)"/>')
T(R + 20, 410, "答案就是原文的下一个 token：自监督学习", 13, INK)
T(R + 20, 432, "在海量文字上反复做，所有参数一起被调", 13, INK)

box(R, 466, RW, 150, "#f6f8fa", LINE, 1)
T(R + 20, 494, "学到了什么", 16, INK, 700)
tag(R + RW - 12, 490, "04 07", GRAY)
for i, ln in enumerate(["规律：搭配语法、词义、事实、常识",
                        "分散在全部参数里，不是数据库",
                        "泛化：没见过的问题也能答",
                        "过拟合：只把见过的背下来"]):
    T(R + 20, 522 + i * 23, ln, 13.5, INK if i < 2 else GRAY)

box(R, 636, RW, 194, "#f6f8fa", LINE, 1)
T(R + 20, 664, "模型里的三类东西", 16, INK, 700)
rows3 = [("参数", "embedding 表、注意力、前馈网络", "的参数表……训练时改，推理时固定"),
         ("临时向量", "每次输入现算，算完就扔，", "不会写回任何一张表"),
         ("KV 缓存", "一次回答里，把算好的 K、V", "存起来给后面的 token 复用")]
for i, (h, a, b) in enumerate(rows3):
    yy = 690 + i * 46
    T(R + 20, yy + 4, h, 13.5, INK, 700)
    T(R + 100, yy + 4, a, 12.5, GRAY)
    T(R + 100, yy + 22, b, 12.5, GRAY)

box(R, 850, RW, ky + 108 - 850, "#e8f5ec", GREEN, 1.8)
T(R + RW / 2, 884, "预测下一个 token 的能力", 16, INK, 700, "middle")
T(R + RW / 2, 916, "= 结构 + 训练", 22, GREEN, 700, "middle")
T(R + RW / 2, 946, "结构：Transformer 决定怎么算", 13, GRAY, 400, "middle")
T(R + RW / 2, 968, "训练：把参数从随机数拧到合适的值", 13, GRAY, 400, "middle")

fy = ky + 108 + 40
T(W / 2, fy, "01 预测下一个 token · 02 分词 · 03 Embedding · 04 怎么学 · 05 注意力 · 06 位置与多头 · 07 拼成 GPT · 08 KV 缓存", 13, MUTED, 400, "middle")
H = fy + 26
svg = HERE / "station1-summary.svg"
svg.write_text("\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {F}>', DEFS,
                                                    f'<rect width="{W}" height="{H}" rx="16" fill="#ffffff"/>'] + o + ["</svg>"]), encoding="utf-8")
subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},{H}", f"--screenshot={HERE / 'station1-summary.png'}", svg.as_uri()],
               check=True, capture_output=True)
print("height", H)
