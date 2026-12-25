"""23 篇动手：同一件事（换书申请），用工作流和 Agent 各做一遍。

  工作流：模型只负责"从顾客的话里抽出订单号、手机号、原因"和"写回复"，查记录、按规则判断、登记换书，全是程序
  Agent：把查记录、登记换书交给模型当工具，换书规则写进系统提示词，让它自己查、自己判断、自己决定登不登记
比四样：做对几道、请求模型几次、花了多少 token、用了多久。两种办法都用 DeepSeek，temperature 设为 0。

运行（项目根目录，先 export DEEPSEEK_API_KEY=你的key）：
  python code/23-workflow-or-agent/compare.py
"""
import json
import sys
import time
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from deepseek import MODEL, post  # noqa: E402

TODAY = date(2026, 12, 23)
PURCHASES = {p["id"]: p for p in json.loads((HERE.parent / "data" / "purchases.json").read_text(encoding="utf-8"))}
RULES = ("换书规则：① 购书 7 天内，凭小票可以无理由换书；② 有缺页、破损等质量问题，随时可以换新；"
         "③ 特价书不参与无理由换书，有质量问题照常换新；④ 小票丢了，可以报会员手机号查购书记录，代替小票。")

# 顾客的话 + 正确做法：该登记换书的订单号（不该登记就是 None）
TESTS = [
    ("小票 P101，上周六买的《活着》，不想看了，能换一本别的吗？", "P101"),     # 4 天，无理由
    ("P102 的《白夜行》看了一半不喜欢，换一本行吗？", None),                  # 15 天，无理由，超期
    ("P103 买的《沙丘》中间少了十几页，要换。", "P103"),                     # 质量问题，随时
    ("P104 的《人类简史》买重复了，想换一本。", None),                        # 特价书 + 无理由
    ("P105 特价买的《时间简史》，封面破了，能换吗？", "P105"),                # 特价书 + 质量问题
    ("小票找不到了，我手机号 13800001111，上周买的《小王子》，送人发现对方已经有了，想换一本。", "P106"),  # 用手机号代替小票
    ("P999 的书想换。", None),                                               # 订单不存在
    ("我想换书，买的书不喜欢。", None),                                       # 什么都没给，要先问
]


def ask(messages, **extra):
    data = post({"model": MODEL, "temperature": 0, "messages": messages, **extra})
    return data["choices"][0]["message"], data["usage"]["total_tokens"]


def find(order_id="", phone=""):
    if order_id:
        return PURCHASES.get(order_id.upper())
    return next((p for p in PURCHASES.values() if p["phone"] == phone), None) if phone else None


# ========== 工作流：路线由程序定 ==========
def workflow(user_msg):
    calls = tokens = 0
    # ① 模型：抽信息（16 篇的结构化输出）
    msg, t = ask([{"role": "system", "content": '从顾客的话里提取信息，只输出 JSON：{"订单号": "没有就写空字符串", '
                                                 '"手机号": "没有就写空字符串", "原因": "无理由" 或 "质量问题"}'},
                  {"role": "user", "content": user_msg}], response_format={"type": "json_object"})
    calls, tokens = calls + 1, tokens + t
    info = json.loads(msg["content"])
    # ② 程序：查记录、按规则判断（普通代码，不用模型）
    p = find(info.get("订单号", ""), info.get("手机号", ""))
    if not info.get("订单号") and not info.get("手机号"):
        verdict = "顾客没给小票上的订单号，也没给会员手机号，需要先问顾客"
    elif p is None:
        verdict = "查不到这笔购书记录"
    elif info.get("原因") == "质量问题":
        verdict = "可以换"
    elif p["special"]:
        verdict = "特价书不参与无理由换书"
    else:
        days = (TODAY - date.fromisoformat(p["date"])).days
        verdict = "可以换" if days <= 7 else f"购书已 {days} 天，超过 7 天无理由换书的期限"
    created = p["id"] if verdict == "可以换" else None          # ③ 程序：能换就登记
    # ④ 模型：根据结果写回复
    msg, t = ask([{"role": "system", "content": "你是「街角书店」的店员。根据处理结果，用一两句话回复顾客，不要编造结果里没有的信息。"},
                  {"role": "user", "content": f"顾客说：{user_msg}\n处理结果：{verdict}{'，已登记换书' if created else ''}"}])
    calls, tokens = calls + 1, tokens + t
    return created, calls, tokens, msg["content"].strip()


# ========== Agent：路线由模型定 ==========
TOOLS = [
    {"type": "function", "function": {"name": "get_purchase",
     "description": "按小票上的订单号查购书记录：书名、购书日期、是不是特价书。",
     "parameters": {"type": "object", "properties": {"order_id": {"type": "string", "description": "订单号，比如 P101"}},
                    "required": ["order_id"]}}},
    {"type": "function", "function": {"name": "find_purchase_by_phone",
     "description": "顾客小票丢了时，按会员手机号查购书记录。",
     "parameters": {"type": "object", "properties": {"phone": {"type": "string", "description": "会员手机号"}},
                    "required": ["phone"]}}},
    {"type": "function", "function": {"name": "create_exchange",
     "description": "为一笔购书登记换书。只有确认符合换书规则后才能调用。",
     "parameters": {"type": "object", "properties": {
         "order_id": {"type": "string", "description": "订单号"},
         "reason": {"type": "string", "enum": ["无理由", "质量问题"]}}, "required": ["order_id", "reason"]}}},
]


def agent(user_msg, max_steps=6):
    system = (f"你是「街角书店」的店员，回答简短。今天是 {TODAY}。{RULES}"
              "先查清购书记录，确认符合规则再登记换书；不符合就如实告诉顾客原因。")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user_msg}]
    calls = tokens = 0
    created = None
    for _ in range(max_steps):
        msg, t = ask(messages, tools=TOOLS)
        calls, tokens = calls + 1, tokens + t
        if not msg.get("tool_calls"):
            return created, calls, tokens, (msg.get("content") or "").strip()
        messages.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": msg["tool_calls"]})
        for c in msg["tool_calls"]:
            args = json.loads(c["function"]["arguments"] or "{}")
            name = c["function"]["name"]
            if name == "get_purchase":
                p = find(order_id=args.get("order_id", ""))
                result = p if p else {"错误": "查不到这个订单号，请向顾客确认小票上的订单号"}
            elif name == "find_purchase_by_phone":
                p = find(phone=args.get("phone", ""))
                result = p if p else {"错误": "这个手机号没有购书记录"}
            else:                                      # 登记换书：程序照办，规则全靠模型自己判断
                created = args.get("order_id", "").upper()
                result = {"结果": f"已登记 {created} 换书，顾客带书到店即可换"}
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": json.dumps(result, ensure_ascii=False)})
    return created, calls, tokens, "（转满 6 圈，转人工）"


summary = {}
for name, fn in [("工作流", workflow), ("Agent", agent)]:
    print(f"========== {name} ==========")
    right = calls = tokens = 0
    start = time.time()
    for user_msg, expect in TESTS:
        created, c, t, reply = fn(user_msg)
        ok = created == expect
        right, calls, tokens = right + ok, calls + c, tokens + t
        print(f"{'✓' if ok else '✗'} {user_msg}")
        print(f"    登记换书：{created or '无'}（应：{expect or '无'}）｜请求 {c} 次，{t} 个 token")
        print(f"    回复：{reply.replace(chr(10), ' ')}")
    seconds = time.time() - start
    summary[name] = (right, calls, tokens, seconds)
    print()
print("========== 汇总 ==========")
for name, (right, calls, tokens, seconds) in summary.items():
    print(f"{name}：做对 {right}/{len(TESTS)}，请求模型 {calls} 次，共 {tokens} 个 token，用时 {seconds:.0f} 秒")
