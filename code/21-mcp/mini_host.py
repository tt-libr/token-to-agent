"""一个迷你 Host：把书店 MCP Server 的工具交给 DeepSeek，完整走一遍"模型 → Host → Server"两段路。

  第一段（模型 ↔ Host）：19 篇的 Function calling，模型只写申请单；
  第二段（Host ↔ Server）：MCP，Host 用 tools/call 让 Server 去办。
模型那边看到的只是一份普通的 tools 清单，它不知道背后有 MCP。

运行（项目根目录，先 export DEEPSEEK_API_KEY=你的key）：
  python code/21-mcp/mini_host.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "common"))
from deepseek import MODEL, post  # noqa: E402
from mcp_client import SERVER, MCPClient  # noqa: E402

SYSTEM = "你是「街角书店」的线上店员，回答简短。库存、价格、预订状态必须用工具查，不要自己猜。"

# Host 启动时：挨个启动配置好的 Server，问它们有哪些工具。这里只接了一个
SERVERS = {"bookstore": [sys.executable, str(SERVER)]}
clients, tools, owner = {}, [], {}
for sname, command in SERVERS.items():
    clients[sname] = MCPClient(command)
    for t in clients[sname].list_tools():
        full = f"{sname}__{t['name']}"                 # 工具名前加 Server 名，两个 Server 都有同名工具也不怕
        owner[full] = (sname, t["name"])
        # MCP 的工具说明 → API 的 tools：换个外壳，inputSchema 改回 parameters
        tools.append({"type": "function", "function": {
            "name": full, "description": t["description"], "parameters": t["inputSchema"]}})
print(f"【Host 启动】从 {len(SERVERS)} 个 Server 拿到 {len(tools)} 个工具，交给模型的名字："
      f"{', '.join(t['function']['name'] for t in tools)}\n")


def call_via_mcp(full_name, arguments):
    """第二段路：Host 认出工具属于哪个 Server，用 MCP 的 tools/call 发过去，把结果整理成给模型看的文字。"""
    sname, tname = owner[full_name]
    print(f"  【Host → {sname} Server】tools/call  {tname}  {json.dumps(arguments, ensure_ascii=False)}")
    reply = clients[sname].call_tool(tname, arguments)
    if "error" in reply:                               # 程序之间的错：Host 自己处理，只告诉模型"用不了"
        print(f"  【Server 回复】error {reply['error']['code']}：{reply['error']['message']}")
        return "这个工具暂时用不了，请告诉顾客稍后再试或转人工。"
    text = "".join(c["text"] for c in reply["result"]["content"] if c["type"] == "text")
    print(f"  【Server 回复】isError={str(reply['result']['isError']).lower()}  {text}")
    return text                                        # 办事时的错（isError）也交给模型看，它好接着处理


def ask(question, max_rounds=5):
    print(f"顾客：{question}")
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
    for _ in range(max_rounds):
        msg = post({"model": MODEL, "temperature": 0, "messages": messages, "tools": tools})["choices"][0]["message"]
        if not msg.get("tool_calls"):
            print(f"  【回答】{msg['content']}\n")
            return
        messages.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": msg["tool_calls"]})
        for call in msg["tool_calls"]:                 # 第一段路：模型写的申请单
            name, arguments = call["function"]["name"], call["function"]["arguments"]
            print(f"  【模型的申请单】{name}({arguments})")
            text = call_via_mcp(name, json.loads(arguments))
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": text})
    print("  【Host】超过 5 轮，停下来转人工\n")


ask("《三体》还有吗？多少钱？")
ask("我订的《流浪地球》到了吗？预订号 Y0012")
ask("帮我看看预订号 Y0099 的书到了没有")

for c in clients.values():
    c.close()
