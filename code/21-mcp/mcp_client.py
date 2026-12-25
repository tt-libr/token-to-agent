"""手写一个最小的 MCP Client（不用任何库）：把 Server 当子程序启动，一条一条发消息。

直接运行时，把来回的原始消息全打印出来；mini_host.py 也用这里的 MCPClient 和 Server 通话。

运行（项目根目录）：
  python code/21-mcp/mcp_client.py
"""
import json
import os
import subprocess
import sys
from pathlib import Path

SERVER = Path(__file__).resolve().parent / "bookstore_server.py"
META = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientInfo": {"name": "my-client", "version": "0.1.0"},
        "io.modelcontextprotocol/clientCapabilities": {}}


class MCPClient:
    """Host 里负责和"某一个" Server 通话的那部分：一个 Server 一个 Client。"""

    def __init__(self, command, env=None, verbose=False):
        # 像 Host 一样把 Server 当作小程序启动，通过它的标准输入、标准输出收发消息；
        # 标准错误是 Server 的调试信息，这里收下不看
        self.proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                                     env={**os.environ, **(env or {})})
        self.next_id = 0
        self.verbose = verbose
        self.meta_shown = False

    def request(self, method, params=None, meta=META):
        """发一条请求，等回复。每条请求都在 _meta 里带上协议版本：Server 不记得之前的消息。"""
        self.next_id += 1
        msg = {"jsonrpc": "2.0", "id": self.next_id, "method": method,
               "params": {**(params or {}), "_meta": meta}}
        line = json.dumps(msg, ensure_ascii=False)
        if self.verbose:
            shown = line
            if self.meta_shown and meta is META:       # 打印时省略重复的 _meta，实际发出去的每条都带着
                shown = json.dumps({**msg, "params": {**msg["params"], "_meta": "（同上）"}}, ensure_ascii=False)
            self.meta_shown = True
            print(f"→ {shown}")
        self.proc.stdin.write(line + "\n")
        self.proc.stdin.flush()
        reply = self.last_line = self.proc.stdout.readline()
        if self.verbose:
            print(f"← {reply.strip()}\n")
        return json.loads(reply)

    def list_tools(self):
        return self.request("tools/list")["result"]["tools"]

    def call_tool(self, name, arguments):
        return self.request("tools/call", {"name": name, "arguments": arguments})

    def close(self):
        self.proc.stdin.close()                        # 关掉 Server 的标准输入，就是"该下班了"
        self.proc.wait()


if __name__ == "__main__":
    server = [sys.executable, str(SERVER)]
    c = MCPClient(server, verbose=True)

    print("========== ① 你是谁？（server/discover，可选） ==========")
    c.request("server/discover")

    print("========== ② 你有哪些工具？（tools/list） ==========")
    tools = c.list_tools()
    print(f"拿到 {len(tools)} 个工具：{', '.join(t['name'] for t in tools)}\n")

    print("========== ③ 调用工具（tools/call） ==========")
    c.call_tool("get_stock", {"title": "三体"})
    c.call_tool("get_reservation", {"reservation_id": "Y0012"})
    c.call_tool("get_reservation", {"reservation_id": "Y0099"})

    print("========== ④ 请求本身不对：JSON-RPC 的 error ==========")
    c.call_tool("refund_all", {})
    c.request("resources/list")
    c.request("tools/list", meta={**META, "io.modelcontextprotocol/protocolVersion": "2025-11-25"})
    c.close()

    print("========== ⑤ 调试信息错打到标准输出，会怎样？ ==========")
    bad = MCPClient(server, env={"DEBUG_TO_STDOUT": "1"})
    try:
        bad.list_tools()
    except json.JSONDecodeError as e:
        print(f"Client 读到的第一行：{bad.last_line.strip()}")
        print(f"解析失败：{type(e).__name__}: {e}")
    bad.close()
