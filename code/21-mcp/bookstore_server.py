"""手写一个最小的 MCP Server（本地、stdio，不用任何库），按 2026-07-28 版协议。

从标准输入一行一行读 JSON-RPC 消息，往标准输出一行一行写回复。摆出书店的两个工具：查库存、查预订。
真正干活的函数直接用 19 篇的 bookstore_tools.py，这里只负责"按 MCP 的规格摆出来、按 MCP 的规格回话"。

这个文件不用直接运行，由 Client（mcp_client.py）或别的 Host 把它当子程序启动。
注意：标准输出只能写协议消息，调试信息要打印到标准错误（stderr），不然会把对话搞乱。
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "19-function-calling"))
from bookstore_tools import TOOLS as FC_TOOLS, get_reservation, get_stock  # noqa: E402

PROTOCOL_VERSION = "2026-07-28"
SERVER_INFO = {"name": "bookstore", "version": "0.1.0"}
# 缓存提示（这一版协议要求 server/discover、tools/list 必须带）：工具清单对谁都一样，一小时内可以不用再问
CACHE = {"ttlMs": 3600000, "cacheScope": "public"}

# ---------- 工具说明：和 19 篇 API 里的 tools 是同一份，只是换个外壳，parameters 改叫 inputSchema ----------
TOOLS = [{"name": t["function"]["name"],
          "description": t["function"]["description"],
          "inputSchema": t["function"]["parameters"]}
         for t in FC_TOOLS if t["function"]["name"] in ("get_stock", "get_reservation")]
FUNCTIONS = {"get_stock": get_stock, "get_reservation": get_reservation}

# 演示用的开关：把调试信息错打到标准输出，看看会发生什么（mcp_client.py 最后一段会打开它）
DEBUG_TO_STDOUT = os.environ.get("DEBUG_TO_STDOUT") == "1"


def log(text):
    print(f"[server] {text}", file=sys.stdout if DEBUG_TO_STDOUT else sys.stderr, flush=True)


def error(mid, code, message, data=None):
    """请求本身不对：走 JSON-RPC 的 error，是程序之间的错。"""
    err = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": "2.0", "id": mid, "error": err}


def result(mid, body):
    body = {"resultType": "complete", **body, "_meta": {"io.modelcontextprotocol/serverInfo": SERVER_INFO}}
    return {"jsonrpc": "2.0", "id": mid, "result": body}


def handle(msg):
    """处理一条消息，返回回复；通知（没有 id）不用回复，返回 None。"""
    method, params, mid = msg.get("method"), msg.get("params") or {}, msg.get("id")
    if mid is None:
        return None
    # 无状态：每条请求自己在 _meta 里带上协议版本，Server 不靠"之前握过手"来记住任何事
    version = params.get("_meta", {}).get("io.modelcontextprotocol/protocolVersion")
    if version is None:
        return error(mid, -32602, "请求里缺少 _meta 的协议版本")
    if version != PROTOCOL_VERSION:
        return error(mid, -32022, f"不支持协议版本 {version}", {"supported": [PROTOCOL_VERSION]})

    if method == "server/discover":                    # 你是谁、支持哪些版本、有哪些能力？
        return result(mid, {"supportedVersions": [PROTOCOL_VERSION], "capabilities": {"tools": {}},
                            "instructions": "街角书店的库存和预订查询。", **CACHE})
    if method == "tools/list":                         # 你有哪些工具？
        return result(mid, {"tools": TOOLS, **CACHE})
    if method == "tools/call":                         # 调用一个工具
        fn = FUNCTIONS.get(params.get("name"))
        if fn is None:
            return error(mid, -32602, f"没有这个工具：{params.get('name')}")
        try:
            out = fn(**(params.get("arguments") or {}))
        except TypeError as e:                         # 参数不对：也是工具办事时的错，交给模型看
            out = {"错误": f"参数不对：{e}"}
        is_error = "错误" in out                       # 工具办事时出的错：isError，正常回复
        return result(mid, {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}],
                            "isError": is_error})
    return error(mid, -32601, f"不支持的方法：{method}")


for line in sys.stdin:                                 # 一行就是一条消息
    if not line.strip():
        continue
    msg = json.loads(line)
    log(f"收到 {msg.get('method')}")
    reply = handle(msg)                                # 按 method 分别处理：server/discover、tools/list、tools/call……
    if reply is not None:
        sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
        sys.stdout.flush()                             # 立刻发出去，不然对方一直等
