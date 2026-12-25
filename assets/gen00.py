"""生成 00 篇的学习地图：python3 assets/gen00.py"""
from figlib import AMBER, BLUE, GRAY, GREEN, INK, LINE, PURPLE, RED, SOFT, W, save, text, title

o = []
title(o, "从 Token 到 Agent", "一张学习地图：街角书店的 AI 助手，一站一站长大")

stations = [
    (BLUE, "大模型的本质", "01–08", "它的大脑：其实只会“猜下一个 token”",
     "token · embedding · 梯度下降 · 注意力 · GPT · KV 缓存"),
    (PURPLE, "从续写到助手", "09–14", "从只会接话，到会按规矩回答问题",
     "SFT · RLHF · DPO · GRPO · LoRA · 量化"),
    (GREEN, "让模型按要求干活", "15–18", "按格式交差，照着店里的资料回答",
     "Prompt · 结构化输出 · RAG"),
    (AMBER, "让模型用上工具", "19–21", "能查库存、能预留，接新系统不用重写",
     "Function calling · 工具设计 · MCP"),
    (RED, "Agent 工程", "22–26", "自己一步步办完一件事，而且办得稳",
     "Agent 循环 · 工作流 · 记忆 · Harness · 评估"),
]
LX, CX0, CW, CH, GAP, y0 = 56, 96, 516, 104, 18, 120
text(o, LX, y0 - 12, "起点", 13, GRAY, anchor="middle")
o.append(f'<line x1="{LX}" y1="{y0}" x2="{LX}" y2="{y0 + len(stations) * (CH + GAP)}" stroke="{LINE}" '
         f'stroke-width="3" stroke-dasharray="2 6" stroke-linecap="round"/>')
for i, (color, name, rng, line, tags) in enumerate(stations):
    y = y0 + 8 + i * (CH + GAP)
    o.append(f'<circle cx="{LX}" cy="{y + CH / 2}" r="19" fill="{color}"/>')
    text(o, LX, y + CH / 2 + 6, i + 1, 17, "#ffffff", 700, "middle")
    o.append(f'<rect x="{CX0}" y="{y}" width="{CW}" height="{CH}" rx="12" fill="{SOFT}" stroke="{LINE}"/>')
    o.append(f'<rect x="{CX0}" y="{y}" width="5" height="{CH}" rx="2" fill="{color}"/>')
    text(o, CX0 + 24, y + 34, name, 22, INK, 700)
    name_w = sum(22 if ord(c) > 255 else 13 for c in name)    # 中文字宽约 22，英文和空格窄得多
    text(o, CX0 + 24 + name_w + 14, y + 34, rng, 15, GRAY)
    text(o, CX0 + 24, y + 64, line, 15, INK)
    text(o, CX0 + 24, y + 90, tags, 13, GRAY)
y = y0 + len(stations) * (CH + GAP) + 14
text(o, LX, y, "终点", 13, GRAY, anchor="middle")
text(o, W / 2, y + 34, "起点：一个只会猜字的模型　→　终点：一个能独立办事的书店助手", 14, GRAY, anchor="middle")
save("00-learning-map", y + 60, o)
print("ok")
