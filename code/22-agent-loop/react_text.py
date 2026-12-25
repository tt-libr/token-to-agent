"""22 篇动手（一）：不用 tools 接口，纯靠 prompt 跑一遍 ReAct，看"停止词"有什么用。

ReAct 让模型按固定格式往下写：Thought（想法）→ Action（申请单）→ Observation（工具结果）→ ……
Observation 应该由程序填。这里用 DeepSeek 的"前缀续写"（beta 地址），让模型接着已有的文字往下写：
  ① 不设停止词：让它一口气写完，看它会不会自己把 Observation 也"写"出来
  ② 设停止词 "Observation:"：它一写到这里就停，程序真的去执行工具，把真实结果填进去，再让它接着写

运行（项目根目录，先 export DEEPSEEK_API_KEY=你的key）：
  python code/22-agent-loop/react_text.py
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "common"))
import agent_tools as at  # noqa: E402
from deepseek import MODEL, post  # noqa: E402

SYSTEM = """你是「街角书店」的线上店员。今天是 2026 年 12 月 23 日，星期三。
你可以用这些工具：
- get_reservation(预订号)：查预订的书到没到店
- get_shipment(预订号)：查这本书的快递物流
- hold_book(书名)：帮顾客把一本有货的书留着
按下面的格式一步一步来，每次只写一个 Action：
Thought: 你在想什么
Action: 工具名(参数)
Observation: 工具返回的结果
……（Thought / Action / Observation 可以重复多次）
Thought: 我可以回答了
Final Answer: 给顾客的回答"""
QUESTION = "我订的《流浪地球》怎么还没到？预订号 Y0016。这周到不了的话，直接帮我把《三体》留一本，不用再问我。"


def continue_text(scratchpad, stop=None):
    """前缀续写：把已经写好的文字作为助手消息的开头，模型接着往下写。"""
    body = {"model": MODEL, "temperature": 0, "max_tokens": 600,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": QUESTION},
                         {"role": "assistant", "content": scratchpad, "prefix": True}]}
    if stop:
        body["stop"] = stop
    return post(body, beta=True)["choices"][0]["message"]["content"]


print("========== ① 不设停止词，让它一口气写完 ==========")
at.reset("C003")
print("Thought:" + continue_text("Thought:"))
print(f"\n（程序这边：一个工具都没执行，留书记录：{at.holds() or '无'}）")

print("\n========== ② 设停止词：写到 Observation: 就停，由程序去执行、填结果 ==========")
at.reset("C003")
pad = "Thought:"
for _ in range(6):
    piece = continue_text(pad, stop=["Observation:"])
    pad += piece
    if "Final Answer:" in piece:
        break
    m = re.search(r"Action:\s*(\w+)\((.*?)\)", piece)
    if not m:
        break
    name, arg = m.group(1), m.group(2).strip().strip("\"'《》")
    param = {"get_reservation": "reservation_id", "get_shipment": "reservation_id", "hold_book": "title"}.get(name, "x")
    if name in at.NEEDS_CONFIRM:
        print(f"（程序先问顾客：确认要执行 {name}({arg}) 吗？→ 顾客：确认）")
    result = at.run_tool(name, {param: arg})
    pad += "Observation: " + json.dumps(result, ensure_ascii=False) + "\nThought:"   # 真实结果由程序填进去
print(pad)
print(f"\n（程序这边：留书记录：{at.holds() or '无'}）")
