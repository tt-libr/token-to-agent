"""生成 21 篇的三张图：python3 assets/gen21.py

例子是书店助手；协议按 2026-07-28 版画（无状态、每条请求带 _meta、可选的 server/discover）。
图里的工具名、参数、返回内容，都来自 21 篇 mcp_client.py、mini_host.py 的真实输出。
"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, PURPLE, RED, SOFT, TINT, save

MONO = 'font-family="Menlo, Consolas, monospace"'
MUTED = "#8b949e"
# figlib 只有蓝、灰、绿、紫四种箭头，这里补一个琥珀色、一个红色的
EXTRA = ('<defs>' + ''.join(
    f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for k, c in [("aa", AMBER), ("ar", RED)]) + '</defs>')
MK = {BLUE: "ab", GRAY: "ag", GREEN: "an", PURPLE: "ap", AMBER: "aa", RED: "ar"}


def T(o, x, y, s, size=14, color=INK, weight=400, anchor="start", mono=False):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    f = f" {MONO}" if mono else ""
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}"{f}>{s}</text>')


def title(o, t, sub):
    T(o, 320, 44, t, 26, INK, 700, "middle")
    T(o, 320, 72, sub, 15, GRAY, 400, "middle")


def box(o, x, y, w, h, fill=SOFT, stroke=LINE, sw=1.0, rx=10):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def line(o, x1, y1, x2, y2, col=LINE, w=1.4, arrow=False, dash=""):
    m = f' marker-end="url(#{MK[col]})"' if arrow else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}"{m}{d}/>')


# ========== 图 1：M × N → M + N ==========
o = [EXTRA]
title(o, "MCP：AI 应用的 USB 接口", "3 个 AI 应用，接 4 个系统")
apps = ["书店助手", "Claude Code", "Cursor"]
syss = ["库存系统", "预订系统", "GitHub", "数据库"]
for side, (x0, head, col) in enumerate([(40, "各接各的：3 × 4 = 12 份对接代码", RED),
                                        (330, "有了 MCP：3 + 4 = 7 份", GREEN)]):
    T(o, x0 + 135, 110, head, 13.5, col, 700, "middle")
    ays = [140 + i * 60 for i in range(3)]
    sys_y = [130 + i * 46 for i in range(4)]
    for i, a in enumerate(apps):
        box(o, x0, ays[i], 90, 32, TINT[BLUE], BLUE, 1.2, 8)
        T(o, x0 + 45, ays[i] + 21, a, 11.5, INK, 700, "middle")
    for j, sname in enumerate(syss):
        box(o, x0 + 180, sys_y[j], 90, 32, TINT[AMBER], AMBER, 1.2, 8)
        T(o, x0 + 225, sys_y[j] + 21, sname, 11.5, INK, 700, "middle")
    if side == 0:
        for ay in ays:
            for sy in sys_y:
                line(o, x0 + 90, ay + 16, x0 + 180, sy + 16, RED, 1)
    else:
        hx, hy = x0 + 135, 216
        for ay in ays:
            line(o, x0 + 90, ay + 16, hx - 22, hy, GREEN, 1.4)
        for sy in sys_y:
            line(o, hx + 22, hy, x0 + 180, sy + 16, GREEN, 1.4)
        box(o, hx - 22, hy - 14, 44, 28, TINT[GREEN], GREEN, 1.5, 14)
        T(o, hx, hy + 5, "MCP", 11.5, GREEN, 700, "middle")
y = 330
box(o, 40, y, 560, 106)
T(o, 56, y + 28, "• 每个系统按 MCP 包装一次，叫一个 MCP Server；每个 AI 应用支持一次 MCP", 13)
T(o, 56, y + 54, "• MCP 本身不是工具，就像 USB 不是鼠标：它是「工具怎么接进来」的规格", 13)
T(o, 56, y + 80, "• 5 个应用接 8 个系统：各接各的要 40 份，有了 MCP 只要 13 份", 13)
save("21-usb", y + 128, o)

# ========== 图 2：三个角色，两段路 ==========
o = [EXTRA]
title(o, "模型、Host、Server：两段路，两套规矩", "模型不知道 MCP 的存在：在它眼里，这只是工具清单里的一项")
y = 110
box(o, 40, y, 96, 70, TINT[PURPLE], PURPLE, 1.6, 10)
T(o, 88, y + 32, "模型", 15, PURPLE, 700, "middle")
T(o, 88, y + 54, "只写申请单", 11.5, GRAY, 400, "middle")
box(o, 230, y - 20, 160, 110, TINT[BLUE], BLUE, 1.6, 10)
T(o, 310, y + 6, "Host", 15, BLUE, 700, "middle")
T(o, 310, y + 26, "比如书店助手的程序", 11, GRAY, 400, "middle")
for k, cy in enumerate([y + 42, y + 68]):
    box(o, 252, cy - 10, 116, 22, "#ffffff", BLUE, 1, 6)
    T(o, 310, cy + 5, f"Client {'AB'[k]}", 11.5, BLUE, 700, "middle")
for sy, nm in [(y - 14, "Server：书店"), (y + 56, "Server：快递公司")]:
    box(o, 460, sy, 140, 44, TINT[AMBER], AMBER, 1.6, 10)
    T(o, 530, sy + 27, nm, 12.5, INK, 700, "middle")
line(o, 136, y + 35, 228, y + 35, PURPLE, 2, True)
line(o, 368, y + 42, 458, y + 10, AMBER, 2, True)
line(o, 368, y + 68, 458, y + 76, AMBER, 2, True)
T(o, 182, y + 24, "Function", 11, PURPLE, 700, "middle")
T(o, 182, y + 54, "calling", 11, PURPLE, 700, "middle")
T(o, 414, y + 52, "MCP", 12, AMBER, 700, "middle")
y = 232
steps = [("启动时", "Host 启动每个 Server，问 tools/list；工具名前加 Server 名，汇成一张清单", BLUE),
         ("① ②", "清单作为 tools 发给模型；模型写申请单：bookstore__get_stock(三体)", PURPLE),
         ("③ ④", "Host 认出它属于书店 Server，去掉前缀发 tools/call；Server 查完返回", AMBER),
         ("⑤", "Host 把「23 元，还剩 1 本」作为工具结果拼回前文，模型写回答", PURPLE)]
for a, b, col in steps:
    box(o, 40, y, 560, 38, "#ffffff", LINE, 1, 8)
    T(o, 56, y + 24, a, 12.5, col, 700)
    T(o, 116, y + 24, b, 12.5, INK)
    y += 46
y += 6
box(o, 40, y, 560, 80)
T(o, 56, y + 30, "• 接几个 Server，Host 里就有几个 Client，一对一", 13)
T(o, 56, y + 56, "• 模型那段是 19 篇的 Function calling，MCP 只管 Host 和 Server 之间", 13)
save("21-roles", y + 102, o)

# ========== 图 3：Client 和 Server 之间的消息 ==========
o = [EXTRA]
title(o, "Client 和 Server 之间：一行一条 JSON 消息", "2026-07-28 版协议（本地 Server，走标准输入、标准输出）")
CX, SX = 120, 520
box(o, CX - 60, 96, 120, 34, TINT[BLUE], BLUE, 1.5, 17)
T(o, CX, 118, "Client", 14, BLUE, 700, "middle")
box(o, SX - 60, 96, 120, 34, TINT[AMBER], AMBER, 1.5, 17)
T(o, SX, 118, "Server", 14, AMBER, 700, "middle")
msgs = [("→", "server/discover：你是谁？支持哪个版本？", "可选", INK),
        ("←", "bookstore；支持 2026-07-28；我有 tools", "", INK),
        ("→", "tools/list：你有哪些工具？", "问工具", INK),
        ("←", "get_stock、get_reservation：名字 + 描述 + inputSchema", "", INK),
        ("→", "tools/call：get_stock，title = 三体", "调工具", INK),
        ("←", "content：23 元，库存 1 本；isError: false", "", INK),
        ("→", "tools/call：get_reservation，reservation_id = Y0099", "", INK),
        ("←", "content：预订号 Y0099 不存在，请向顾客确认；isError: true", "", RED)]
y = 150
line(o, CX, 130, CX, 150 + len(msgs) * 42, LINE, 2, False, "5 4")
line(o, SX, 130, SX, 150 + len(msgs) * 42, LINE, 2, False, "5 4")
for d, txt, tag, col in msgs:
    if tag:
        T(o, 40, y + 14, tag, 12, MUTED, 700)
    if d == "→":
        line(o, CX, y + 26, SX - 2, y + 26, BLUE, 1.8, True)
    else:
        line(o, SX, y + 26, CX + 2, y + 26, AMBER, 1.8, True)
    T(o, 320, y + 18, txt, 11.5, col, 400, "middle")
    y += 42
y += 12
box(o, 40, y, 560, 104, TINT[PURPLE], PURPLE, 1.4)
T(o, 56, y + 28, "无状态：Server 不记得前面的消息", 13.5, PURPLE, 700)
T(o, 56, y + 54, "每条请求都在 _meta 里自己带上协议版本、Client 的能力，不用先握手", 12.5, INK)
T(o, 56, y + 80, "2025-11-25 及更早的版本要先握手（initialize），新老都支持的 Host 会退回老做法", 12.5, INK)
save("21-messages", y + 126, o)
print("ok")
