"""生成 19 篇的两张图：python3 assets/gen19.py

例子是书店助手查库存；
图里的申请单、执行结果、前文片段，都来自 19 篇两个动手脚本的真实输出。
"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, TINT, save

MONO = 'font-family="Menlo, Consolas, monospace"'
MUTED = "#8b949e"


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start", mono=False):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    f = f" {MONO}" if mono else ""
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}"{f}>{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def box(o, x, y, w, h, fill="#f6f8fa", stroke=LINE, sw=1.0, rx=10):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


# ========== 图 1：一次完整的往返 ==========
o = []
title(o, "一次工具调用：请求模型两次", "模型只写申请单，真正动手的是你的程序")
PX, MX = 150, 490
box(o, PX - 80, 92, 160, 36, TINT[BLUE], BLUE, 1.5, 18)
T(o, PX, 115, "你的程序", 14, BLUE, 700, "middle")
box(o, MX - 80, 92, 160, 36, TINT[GREEN], GREEN, 1.5, 18)
T(o, MX, 115, "模型", 14, GREEN, 700, "middle")
steps = [("→", "① 问题 + 工具清单（名字、描述、参数的 JSON Schema）", None),
         ("←", "② 申请单：get_stock(title=\"三体\")", "finish_reason = tool_calls"),
         ("self", "③ 检查参数，真正去查库存：《三体》23 元，还剩 1 本", None),
         ("→", "④ 整段对话 + 申请单 + 执行结果，一起发回去", None),
         ("←", "⑤ 回答：《三体》现在只剩 1 本，价格 23 元", "finish_reason = stop")]
y = 150
for x in (PX, MX):
    o.append(f'<line x1="{x}" y1="128" x2="{x}" y2="{150 + len(steps) * 62}" stroke="{LINE}" stroke-width="2" stroke-dasharray="5 4"/>')
for kind, txt, note in steps:
    if kind == "self":
        box(o, PX - 70, y + 6, 470, 34, TINT[AMBER], AMBER, 1.3, 8)
        T(o, PX - 58, y + 28, txt, 12.5, INK, 700)
    else:
        x1, x2, mk, col = (PX, MX, "an", GREEN) if kind == "→" else (MX, PX, "ab", BLUE)
        o.append(f'<line x1="{x1}" y1="{y + 30}" x2="{x2 + (-8 if kind == "→" else 8)}" y2="{y + 30}" stroke="{col}" stroke-width="2" marker-end="url(#{mk})"/>')
        T(o, 320, y + 22, txt, 12.5, INK, 700, "middle")
        if note:
            T(o, 320, y + 48, note, 11.5, MUTED, 400, "middle", mono=True)
    y += 62
y += 10
box(o, 40, y, 560, 80)
T(o, 56, y + 30, "• 模型没有记忆：第二次请求必须带上整段对话，否则它不知道结果是干什么用的", 13)
T(o, 56, y + 56, "• 程序就是一个循环：回的是 tool_calls 就执行、再问；回的是 stop 就交给顾客", 13)
save("19-round-trip", y + 102, o)

# ========== 图 2：API 里看到的 vs 模型看到的 ==========
o = []
title(o, "API 里整整齐齐，到了模型那里全是文字", "以 Qwen2.5 为例：对话模板把工具清单、申请单、结果都拼成一段前文")
rows = [("tools 参数", ["<|im_start|>system", "你是「街角书店」的线上店员。", "# Tools", "<tools>", "{\"name\": \"get_stock\", ...}", "</tools>"],
         "拼进系统提示词：你有这些工具，要用就按格式写"),
        ("tool_calls 字段", ["<tool_call>", "{\"name\": \"get_stock\",", " \"arguments\": {\"title\": \"三体\"}}", "</tool_call>"],
         "模型写出的一段文字，服务器把它拆出来，包装成 tool_calls"),
        ("role: \"tool\"", ["<|im_start|>user", "<tool_response>", "{\"书名\": \"三体\", \"价格\": \"23 元\", \"库存\": \"1 本\"}", "</tool_response>"],
         "执行结果以 user 身份、包在标签里拼进下一轮前文")]
y = 100
for api, lines, note in rows:
    box(o, 40, y, 150, 30, TINT[BLUE], BLUE, 1.3, 8)
    T(o, 115, y + 20, api, 12.5, BLUE, 700, "middle", mono=True)
    o.append(f'<line x1="196" y1="{y + 15}" x2="222" y2="{y + 15}" stroke="{GRAY}" stroke-width="2" marker-end="url(#ag)"/>')
    h = 16 + len(lines) * 18
    box(o, 230, y, 370, h, "#1f2328", "#1f2328", 1, 8)
    for j, ln in enumerate(lines):
        T(o, 244, y + 22 + j * 18, ln, 11.5, "#e6edf3", 400, "start", mono=True)
    T(o, 230, y + h + 20, note, 12.5, GRAY)
    y += h + 40
box(o, 40, y, 560, 80)
T(o, 56, y + 30, "• 模型会按这个格式写，是因为 SFT 时学过大量带工具的对话", 13)
T(o, 56, y + 56, "• 各家模型的标签不一样，API 把它们统一包装成 tool_calls，换模型不用改代码", 13)
save("19-prompt-view", y + 102, o)
