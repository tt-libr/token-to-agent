"""生成 09 篇的六张图：python3 assets/gen09.py

图 1、图 5 的回答来自 code/09-sft/base_vs_instruct.py 的真实输出；
图 6 的损失来自 code/09-sft/template_and_mask.py 的真实输出。
"""
import re

from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, PURPLE, RED, SOFT, TINT, W, arrow, box, save, text, title

MONO = 'font-family="SF Mono, Menlo, Consolas, PingFang SC, monospace"'
MUTED = "#8b949e"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def t(o, x, y, s, size=14, color=INK, weight=400, anchor="start", font=""):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
             f'font-weight="{weight}" fill="{color}" {font}>{esc(s)}</text>')


def mono_line(o, x, y, s, size=13.5):
    """[...] 里的是特殊 token，画成紫色小方框"""
    cx = x
    for part in re.split(r"(\[<\|[a-z_]+\|>\])", s):
        if not part:
            continue
        if part.startswith("["):
            tok = part[1:-1]
            w = len(tok) * 8.2 + 8
            o.append(f'<rect x="{cx:.1f}" y="{y - 15}" width="{w:.1f}" height="21" rx="4" fill="{PURPLE}" '
                     f'fill-opacity="0.14" stroke="{PURPLE}" stroke-width="1"/>')
            t(o, cx + 4, y, tok, 12.5, PURPLE, 700, font=MONO)
            cx += w + 2
        else:
            t(o, cx, y, part, size, INK, font=MONO)
            cx += sum(size * 1.02 if ord(c) > 127 else size * 0.6 for c in part)


# ========== 图 2：第 2 站地图 ==========
o = []
title(o, "第 2 站地图：从续写到助手", "预训练之后的这些训练，统称后训练")
ROWS = [
    ("预训练", "第 1 站", "读遍图书馆", "海量网页、书、代码", "基座模型：知识很多，但只会接着写", GRAY),
    ("SFT", "09 篇", "照着标准回答学", "问题 + 一个标准回答", "会一问一答，答完就停", BLUE),
    ("偏好训练", "10 RLHF · 11 DPO", "学会哪个回答更好", "问题 + 两个回答，人选哪个好", "回答更有用、更合人意", AMBER),
    ("强化学习练推理", "12 GRPO", "能核对答案的题，自己练", "题目 + 标准答案，程序判对错", "学会先想再答", GREEN),
]
y = 100
for i, (name, where, what, data, result, color) in enumerate(ROWS):
    box(o, 32, y, 576, 84, color, rx=10)
    t(o, 50, y + 32, name, 17, color, 700)
    t(o, 50, y + 58, where, 13, GRAY)
    t(o, 210, y + 30, what, 15, INK, 700)
    t(o, 210, y + 52, f"数据：{data}", 13, GRAY)
    t(o, 210, y + 72, f"练出来：{result}", 13, GRAY)
    y += 84
    if i < len(ROWS) - 1:
        arrow(o, 320, y + 2, 320, y + 22)
        y += 26
y += 18
o.append(f'<line x1="32" y1="{y}" x2="608" y2="{y}" stroke="{LINE}" stroke-dasharray="5 4"/>')
y += 30
t(o, 32, y, "两件很实际的事", 15, INK, 700)
y += 14
for k, (name, where, desc) in enumerate([("LoRA", "13 篇", "一张显卡也练得起"), ("量化", "14 篇", "装进自己的电脑")]):
    x = 32 + k * 294
    box(o, x, y, 282, 56, PURPLE, rx=10)
    t(o, x + 18, y + 34, name, 16, PURPLE, 700)
    t(o, x + 80, y + 34, f"{where} · {desc}", 14, INK)
save("09-post-training", y + 80, o)


# ========== 图 3：对话模板 ==========
o = []
title(o, "聊天在模型眼里，还是续写一段文字", "一段对话套上 Qwen 的对话模板之后，交给模型的样子")
L = 40
y = 100
segs = [
    ("系统提示词", GRAY, ["[<|im_start|>]system", "你是街角书店的店员，回答要简短。[<|im_end|>]"]),
    ("顾客", BLUE, ["[<|im_start|>]user", "有没有像《三体》这样的科幻小说？[<|im_end|>]"]),
    ("轮到助手", AMBER, ["[<|im_start|>]assistant"]),
]
for label, color, lines in segs:
    h = 20 + len(lines) * 26
    box(o, L + 110, y, 450, h, color, rx=8)
    t(o, L + 96, y + h / 2 + 5, label, 13, color, 700, "end")
    for j, ln in enumerate(lines):
        mono_line(o, L + 126, y + 30 + j * 26, ln)
    y += h + 10
t(o, L + 126, y + 6, "↑ 程序（apply_chat_template）拼到这里为止", 13, AMBER, 700)
y += 30
box(o, L + 110, y, 450, 46, GREEN, rx=8)
o[-1] = o[-1].replace('stroke-width="1.5"', 'stroke-width="2"')
t(o, L + 96, y + 28, "模型续写", 13, GREEN, 700, "end")
mono_line(o, L + 126, y + 29, "有，推荐《球状闪电》，也是刘慈欣写的。[<|im_end|>]")
y += 60
t(o, L + 126, y, "↑ 写出 <|im_end|>，程序就停（和 01 篇的〔结束〕一样）", 13, GREEN, 700)
y += 26
box(o, 40, y, 560, 100, GRAY, fill=SOFT)
t(o, 56, y + 28, "• 紫色小方框是特殊 token：<|im_start|> 编号 151644，<|im_end|> 编号 151645", 13)
t(o, 56, y + 52, "• system、user、assistant 标明这一段是谁说的", 13)
t(o, 56, y + 76, "• 不写系统提示词时，Qwen 的模板会自动补上一段默认的英文", 13)
save("09-chat-template", y + 122, o)


# ========== 图 4：一份 SFT 训练数据 ==========
o = []
title(o, "一份 SFT 训练数据：从原始对话到交给模型", "以书店的一段两轮对话为例")
y = 96
t(o, 40, y + 14, "① 原始数据：按顺序列出每句话是谁说的", 15, INK, 700)
y += 26
js = ['{"messages": [',
      '  {"role": "system", "content": "你是街角书店的店员，回答要简短。"},',
      '  {"role": "user", "content": "有没有像《三体》这样的科幻小说？"},',
      '  {"role": "assistant", "content": "有，推荐《球状闪电》，也是刘慈欣写的。"},',
      '  {"role": "user", "content": "店里有货吗？"},',
      '  {"role": "assistant", "content": "有，还剩最后一本。"}',
      ']}']
box(o, 40, y, 560, 22 * len(js) + 20, GRAY, fill=SOFT, rx=8)
for j, ln in enumerate(js):
    t(o, 54, y + 26 + j * 22, ln.replace("  ", "\u00a0\u00a0"), 11.5, INK, font=MONO)
y += 22 * len(js) + 20 + 14
t(o, 320, y + 10, "↓ 套上对话模板（apply_chat_template）", 13, GRAY, 700, "middle")
y += 26
t(o, 40, y + 14, "② 拼成一整段文字：绿色是算损失的部分，其他全部遮掉", 15, INK, 700)
y += 26
rows = [
    ("[<|im_start|>]system", 0), ("你是街角书店的店员，回答要简短。[<|im_end|>]", 0),
    ("[<|im_start|>]user", 0), ("有没有像《三体》这样的科幻小说？[<|im_end|>]", 0),
    ("[<|im_start|>]assistant", 0), ("有，推荐《球状闪电》，也是刘慈欣写的。[<|im_end|>]", 1),
    ("[<|im_start|>]user", 0), ("店里有货吗？[<|im_end|>]", 0),
    ("[<|im_start|>]assistant", 0), ("有，还剩最后一本。[<|im_end|>]", 1),
]
H = 26 * len(rows) + 20
box(o, 40, y, 560, H, INK, fill="#ffffff", rx=8)
for j, (ln, ans) in enumerate(rows):
    yy = y + 28 + j * 26
    if ans:
        o.append(f'<rect x="48" y="{yy - 18}" width="544" height="25" rx="4" fill="{GREEN}" fill-opacity="0.16" '
                 f'stroke="{GREEN}" stroke-width="1.2"/>')
    mono_line(o, 56, yy, ln)
y += H + 18
box(o, 40, y, 560, 100, GRAY, fill=SOFT)
t(o, 56, y + 28, "• 每一轮助手的回答都算，包括末尾的 <|im_end|>：模型在这里学会答完就停", 13)
t(o, 56, y + 52, "• 系统提示词、顾客的话、<|im_start|>assistant 这些模板都不算", 13)
t(o, 56, y + 76, "• 第二轮回答能看到第一轮的全部内容，模型就是这样学会联系上下文的", 13)
save("09-sft-data", y + 122, o)
print("图 2-4 ok")


# ========== 图 1：基座模型 vs 指令模型 ==========
# 回答摘自 base_vs_instruct.py 的真实输出，"……"处有删节；token 数是整段回答的
o = []
title(o, "同一个问题，两个模型怎么答", "Qwen2.5-1.5B：基座模型直接接着问题写，指令模型套上对话模板")
cols = [("基座模型 Qwen2.5-1.5B", GRAY), ("指令模型 Qwen2.5-1.5B-Instruct", GREEN)]
for k, (name, color) in enumerate(cols):
    t(o, 40 + k * 290 + 135, 108, name, 14, color, 700, "middle")
rows = [
    ("有没有像《三体》这样的科幻小说？",
     ["《三体》是刘慈欣所著的一部科幻", "小说……《三体》系列小说包括", "《三体》、《三体Ⅱ：黑暗森林》", "和《三体Ⅲ：死神永生》……"],
     "写成一段介绍，没回答「有没有」", "114 个 token",
     ["是的，有很多科幻小说和作品都与", "《三体》一样具有影响力……", "1.《银河帝国》系列（阿西莫夫）", "5.《流浪地球》（刘慈欣著）……"],
     "正面回答，列出书单", "174 个 token"),
    ("《三体》的作者是谁？",
     ["《三体》的作者是刘慈欣。刘慈欣是", "中国当代科幻小说作家，他的作品", "以独特的想象力和深刻的哲学思考", "著称……"],
     "答对了，接着写成百科词条", "97 个 token",
     ["《三体》的作者是刘慈欣。"],
     "一句话答完", "12 个 token"),
    ("推荐一本适合十岁孩子读的书。",
     ["《小王子》是一本适合十岁孩子读", "的书。这本书由法国作家安托万·", "德·圣埃克苏佩里所著，讲述了一个", "来自外星球的小王子的故事……"],
     "答了，但像在写书评", "107 个 token",
     ["《哈利·波特》系列，作者J.K.罗琳。", "这本书是关于一个孤儿在魔法世界", "中的冒险故事，充满了奇幻、幽默", "和友谊的主题……"],
     "直接推荐，说一句理由", "50 个 token"),
]
y = 124
for q, bl, bnote, btok, il, inote, itok in rows:
    t(o, 40, y + 18, f"问：{q}", 14, INK, 700)
    y += 28
    h = 150
    for k, (lines, note, tok) in enumerate([(bl, bnote, btok), (il, inote, itok)]):
        x = 40 + k * 290
        color = cols[k][1]
        box(o, x, y, 270, h, color, fill=SOFT if k == 0 else TINT[GREEN])
        for j, ln in enumerate(lines):
            t(o, x + 14, y + 24 + j * 21, ln, 12.5, INK)
        t(o, x + 14, y + h - 30, note, 13, AMBER if k == 0 else GREEN, 700)
        t(o, x + 14, y + h - 12, tok, 12, MUTED)
    y += h + 16
t(o, 320, y + 6, "基座模型知道答案，但在接着写一篇文章；指令模型知道自己在回答问题，长短跟着问题走", 13, GRAY, 400, "middle")
save("09-base-vs-instruct", y + 30, o)


# ========== 图 5：两个模型 × 套不套模板 ==========
o = []
title(o, "两个模型 × 套不套模板", "同一个问题「有没有像《三体》这样的科幻小说？」，四种组合")
CW, CH, X0, Y0 = 220, 156, 150, 130
t(o, X0 + CW / 2, Y0 - 16, "不套模板", 15, INK, 700, "middle")
t(o, X0 + CW + 20 + CW / 2, Y0 - 16, "套上模板", 15, INK, 700, "middle")
cells = {
    (0, 0): (["《三体》是刘慈欣所著的一部", "科幻小说……这部作品不仅在", "科幻领域取得了巨大成功……"], "写成一段介绍", AMBER),
    (0, 1): (["有没有像《三体》这样的科幻", "小说？uien", "uienassistant", "有没有像《三体》这样的……"], "抄一遍问题，绕圈停不下来", RED),
    (1, 0): (["《三体》是刘慈欣所著的一部", "科幻小说，它以独特的视角和", "深邃的思考……"], "又写成了一段介绍", AMBER),
    (1, 1): (["是的，有很多科幻小说和作品", "都与《三体》一样具有影响力。", "以下是一些著名的科幻小说……"], "正面回答，答完就停", GREEN),
}
for r, name in enumerate(["基座模型", "指令模型"]):
    t(o, X0 - 16, Y0 + r * (CH + 20) + CH / 2 + 5, name, 15, INK, 700, "end")
for (r, c), (lines, note, color) in cells.items():
    x, y = X0 + c * (CW + 20), Y0 + r * (CH + 20)
    box(o, x, y, CW, CH, color, fill=TINT[color] if color == GREEN else SOFT)
    for j, ln in enumerate(lines):
        t(o, x + 14, y + 26 + j * 21, ln, 12.5, INK)
    t(o, x + 14, y + CH - 16, note, 13, color, 700)
y = Y0 + 2 * CH + 20 + 30
box(o, 40, y, 560, 78, GRAY, fill=SOFT)
t(o, 56, y + 30, "指令模型不套模板，和基座模型一样接着写文章：SFT 没有抹掉接话的习惯，", 13)
t(o, 56, y + 54, "<|im_start|>assistant 才是让它切换到「回答」的信号。API 在背后替你套好了模板", 13)
save("09-template-matrix", y + 100, o)


# ========== 图 6：损失掩码（真实数据）==========
losses = [18.59, 4.4, 9.99, 12.84, 5.41, 2.9, 0.38, 0.89, 0.32, 0.59, 7.42, 12.38, 4.43, 2.18, 3.19, 19.61, 1.41,
          14.78, 7.02, 5.03, 6.43, 9.46, 0.16, 3.27, 0.01, 0.0, 1.72, 0.44, 0.24, 1.8, 0.04, 0.0, 0.0, 12.22, 9.91,
          0.93, 1.91, 2.14, 1.08, 9.33, 0.07, 0.02, 2.99, 3.34, 3.57, 0.01, 0.0, 4.89, 0.79, 0.0, 0.0, 16.83, 0.32,
          0.0, 7.59, 1.16, 10.09, 0.05, 0.02, 0.21, 0.0, 0.0, 1.16, 9.01, 3.41, 1.32, 7.55, 3.12, 4.53, 0.03, 0.94,
          0.04, 0.0]
answer = set(range(35, 50)) | set(range(64, 72))
groups = [("系统提示词 + 第一个问题", 0, 35), ("回答①", 35, 50), ("追问", 50, 64), ("回答②", 64, 72)]
o = []
title(o, "损失掩码：只对回答算损失", "Qwen2.5-1.5B-Instruct 给一段两轮对话每个位置算出的真实损失")
X0, X1, PY0, PY1, YMAX = 60, 608, 340, 130, 21
bw = (X1 - X0) / len(losses)
py = lambda v: PY0 - v / YMAX * (PY0 - PY1)
for v in (0, 5, 10, 15, 20):
    o.append(f'<line x1="{X0}" y1="{py(v):.1f}" x2="{X1}" y2="{py(v):.1f}" stroke="#eef1f4"/>')
    t(o, X0 - 8, py(v) + 4, v, 12, MUTED, 400, "end")
for i, v in enumerate(losses):
    x = X0 + i * bw + 1
    h = max(PY0 - py(v), 1.5)
    o.append(f'<rect x="{x:.1f}" y="{PY0 - h:.1f}" width="{bw - 2:.1f}" height="{h:.1f}" rx="1.5" '
             f'fill="{GREEN if i in answer else "#b6c0cc"}"/>')
o.append(f'<line x1="{X0}" y1="{PY0}" x2="{X1}" y2="{PY0}" stroke="{LINE}"/>')
for i, label, dx in [(15, "猜 <|im_end|>：19.61", 0), (51, "猜 <|im_start|>：16.83", 0), (39, "猜「球」：9.33", -6),
                     (56, "猜「货」：10.09", 18)]:
    t(o, X0 + i * bw + bw / 2 + dx, py(losses[i]) - 8, label, 12, GREEN if i in answer else INK, 700, "middle")
for name, a, b in groups:
    xa, xb = X0 + a * bw + 2, X0 + b * bw - 2
    color = GREEN if "回答" in name else GRAY
    o.append(f'<path d="M{xa:.1f},{PY0 + 8} V{PY0 + 14} H{xb:.1f} V{PY0 + 8}" fill="none" stroke="{color}" stroke-width="1.5"/>')
    t(o, (xa + xb) / 2, PY0 + 32, name, 12, color, 700, "middle")
y = PY0 + 60
o.append(f'<rect x="56" y="{y}" width="14" height="14" rx="3" fill="#b6c0cc"/>')
t(o, 76, y + 12, "遮掉，不算损失", 13, INK)
o.append(f'<rect x="200" y="{y}" width="14" height="14" rx="3" fill="{GREEN}"/>')
t(o, 220, y + 12, "算损失", 13, INK)
t(o, 608, y + 12, "横轴：每个位置（按要猜的 token 归类）", 12, MUTED, 400, "end")
y += 32
box(o, 40, y, 560, 100, GRAY, fill=SOFT)
t(o, 56, y + 28, "不加掩码：73 个位置平均 3.81　　加掩码：回答的 23 个位置平均 2.26", 14, INK, 700)
t(o, 56, y + 54, "被遮掉的 50 个位置平均 4.52：问题本来就猜不准，模板位置更是高得离谱；", 13)
t(o, 56, y + 78, "回答里损失高的地方（比如「球」），正是这条数据要教给它的东西", 13)
save("09-loss-mask", y + 122, o)
print("图 1、5、6 ok")
