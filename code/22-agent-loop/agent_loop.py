"""22 篇动手（二）：不用任何框架，写一个 Agent 循环，让书店助手自己一步步把一件事办完。

就是 19 篇那个循环，只是不再"转一圈就停"：模型每一圈看了上一步的结果，自己决定下一步，
直到它不再申请工具。程序在外面设两道闸：最多转 6 圈；同样的工具和参数最多调 2 次。

运行（项目根目录，先 export DEEPSEEK_API_KEY=你的key）：
  python code/22-agent-loop/agent_loop.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "common"))
import agent_tools as at  # noqa: E402
from deepseek import MODEL, post  # noqa: E402

# 模型不知道今天几号（20 篇），由程序写进前文
SYSTEM = ("你是「街角书店」的线上店员，回答简短。今天是 2026 年 12 月 23 日，星期三。"
          "库存、预订、物流必须用工具查，不要自己猜。")
MAX_STEPS = 6          # 闸一：最多转几圈
MAX_REPEAT = 2         # 闸二：同样的工具 + 同样的参数，最多调几次


def run_agent(question, customer, verbose=True):
    """跑一个任务，返回 (请求了模型几次, 共多少 token, 最后的回答)。verbose 时把每一圈打印出来。"""
    say = print if verbose else (lambda *a, **k: None)
    at.reset(customer)
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
    seen, tokens = {}, 0
    for step in range(1, MAX_STEPS + 1):
        data = post({"model": MODEL, "temperature": 0, "messages": messages, "tools": at.TOOLS})
        tokens += data["usage"]["total_tokens"]
        msg = data["choices"][0]["message"]
        if not msg.get("tool_calls"):                  # 不再申请工具：模型认为办完了
            say(f"  【回答】{msg['content']}")
            return step, tokens, msg["content"]
        # 申请单和结果要成对放回前文：模型靠这段越来越长的前文，知道自己查过什么、查到了什么
        messages.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": msg["tool_calls"]})
        for call in msg["tool_calls"]:
            name, args = call["function"]["name"], call["function"]["arguments"]
            key = (name, json.dumps(json.loads(args), sort_keys=True, ensure_ascii=False))
            seen[key] = seen.get(key, 0) + 1
            if seen[key] > MAX_REPEAT:
                result = {"错误": "同样的查询已经做过两次了，不要再重复。请根据已有结果回答顾客。"}
            elif name in at.NEEDS_CONFIRM:             # 会改数据的操作：程序先请顾客确认（这里模拟顾客点了确认）
                say(f"  【程序先问顾客】确认要执行 {name}({args}) 吗？→ 顾客：确认")
                result = at.run_tool(name, args)
            else:
                result = at.run_tool(name, args)
            say(f"  第 {step} 圈  {name}({args}) → {json.dumps(result, ensure_ascii=False)}")
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result, ensure_ascii=False)})
    say("  【程序】转满 6 圈还没办完，停下来如实告诉顾客，转人工")
    return MAX_STEPS, tokens, "（没办完，转人工）"


if __name__ == "__main__":
    CASES = [("C001", "Y0012", "已到店"), ("C005", "Y0018", "这周能到"),
             ("C003", "Y0016", "这周到不了"), ("C004", "Y0017", "快递查不到")]
    ask = "我订的《流浪地球》怎么还没到？预订号 {}。这周到不了的话，直接帮我把《三体》留一本，不用再问我。"
    print("========== 每种情况跑一遍，看每一圈 ==========\n")
    for customer, rid, _ in CASES:
        print(f"顾客 {customer}：{ask.format(rid)}")
        steps, tokens, _ = run_agent(ask.format(rid), customer)
        print(f"  （请求模型 {steps} 次，共 {tokens} 个 token；留书记录：{at.holds() or '无'}）\n")

    # temperature 是 0，回答也不是每次都一样（15 篇）。再各跑两遍，只看结果
    print("========== 再各跑两遍，只看结果 ==========")
    for customer, rid, label in CASES:
        for i in (2, 3):
            steps, tokens, answer = run_agent(ask.format(rid), customer, verbose=False)
            held = "留了《三体》" if at.holds() else "没留"
            print(f"{rid}（{label}）第 {i} 遍：请求 {steps} 次，{held}｜回答：{answer.replace(chr(10), ' ')}")
