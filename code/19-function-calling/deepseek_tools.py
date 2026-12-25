"""19 篇动手（二）：用 DeepSeek API 的 tools 参数，给书店助手装上三个工具。

程序就是一个循环：回复里有 tool_calls 就执行、把结果加进对话、再问一次；没有就把回答交给顾客。
会改数据的工具（留书）执行前，先请顾客确认。

运行（项目根目录，先 export DEEPSEEK_API_KEY=你的key）：
  python code/19-function-calling/deepseek_tools.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "common"))
from bookstore_tools import NEEDS_CONFIRM, TOOLS, run_tool  # noqa: E402
from deepseek import MODEL, chat, post  # noqa: E402

SYSTEM = ("你是「街角书店」的线上店员，回答简短。营业时间：周二到周日 10:00–21:00，每周一店休。"
          "库存、价格、预订状态必须用工具查，不要自己猜。")


def ask_model(messages, show_raw=False):
    """请求一次模型，带上工具清单。"""
    data = post({"model": MODEL, "temperature": 0, "messages": messages, "tools": TOOLS})
    choice = data["choices"][0]
    if show_raw:
        print("  【模型的回复，原样】")
        print("  " + json.dumps({"finish_reason": choice["finish_reason"], "message": choice["message"]},
                                ensure_ascii=False, indent=1).replace("\n", "\n  "))
    return choice["message"]


def customer_confirms(name, arguments):
    """会改数据的操作，程序先问顾客。这里模拟顾客点了"确认"。"""
    print(f"  【程序先问顾客】确认要执行 {name}({arguments}) 吗？→ 顾客：确认")
    return True


def run(messages, show_raw=False, max_rounds=5):
    for _ in range(max_rounds):                       # 设上限，防止停不下来
        msg = ask_model(messages, show_raw)
        show_raw = False
        if not msg.get("tool_calls"):
            print(f"  【回答】{msg['content']}")
            messages.append({"role": "assistant", "content": msg["content"]})
            return
        messages.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": msg["tool_calls"]})
        if len(msg["tool_calls"]) > 1:
            print(f"  （这一次回复里有 {len(msg['tool_calls'])} 张申请单）")
        for call in msg["tool_calls"]:                # 一次可能有好几张申请单
            name, arguments = call["function"]["name"], call["function"]["arguments"]
            print(f"  【申请单】{name}({arguments})")
            if name in NEEDS_CONFIRM and not customer_confirms(name, arguments):
                result = {"错误": "顾客取消了这次操作。"}
            else:
                result = run_tool(name, arguments)
            print(f"  【程序执行】→ {json.dumps(result, ensure_ascii=False)}")
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result, ensure_ascii=False)})
    print("  【程序】超过 5 轮，停下来转人工")


print("【一】《三体》现在还剩几本？")
q = "《三体》现在还剩几本？"
answer, _ = chat([{"role": "system", "content": "你是「街角书店」的线上店员，回答简短。"}, {"role": "user", "content": q}])
print(f"  不给工具：{answer}")
print("  给了工具：")
run([{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}], show_raw=True)

print("\n【二】我上周订的《流浪地球》到了吗？")
convo = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "我上周订的《流浪地球》到了吗？"}]
run(convo)
print("  顾客接着说：预订号是 Y0012")
convo.append({"role": "user", "content": "预订号是 Y0012"})   # 整段对话一起发回去：模型自己不记得前面说过什么
run(convo)

print("\n【三】帮我留一本《球状闪电》，我明天下午去拿。")
convo = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "帮我留一本《球状闪电》，我明天下午去拿。"}]
run(convo)
if convo[-1]["role"] == "assistant" and "？" in convo[-1]["content"]:   # 模型反问了，顾客接着回答
    print("  顾客接着说：好的，留吧")
    convo.append({"role": "user", "content": "好的，留吧"})
    run(convo)

print("\n【四】《三体》和《沙丘》各还剩几本？")
run([{"role": "system", "content": SYSTEM}, {"role": "user", "content": "《三体》和《沙丘》各还剩几本？"}])

print("\n【五】你们几点关门？")
run([{"role": "system", "content": SYSTEM}, {"role": "user", "content": "你们几点关门？"}])
