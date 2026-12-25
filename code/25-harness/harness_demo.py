"""25 篇动手：同一个模型，有没有 harness，一件一个会话干不完的活干得怎么样。

场景：书店的线上留言箱里有 8 条留言，有换书的、问营业时间的、要礼品包装的，还有一条没写订单号。
为了模拟"一次会话干不完"，规定一个会话最多调用 8 次工具，用完就强制结束（相当于前文满了），
一共给 4 个会话接力。同一个模型 DeepSeek 跑两遍，店规完全一样：
  A 裸跑：每个会话从零开始，只给店规
  B 有 harness：工作须知（规则文件）+ progress.json（状态文件，由程序写）+ 开工前程序生成的开工报告
                + 程序拦重复登记

换书规则和购书记录沿用 23 篇（code/data/purchases.json）。

运行（项目根目录，先 export DEEPSEEK_API_KEY=你的key；A、B 两组一条命令跑完，约 2 分钟）：
  python code/25-harness/harness_demo.py
"""
import json
import os
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from deepseek import MODEL, post  # noqa: E402

TODAY = date(2026, 12, 23)
SESSIONS = 4      # 一共接力几个会话
BUDGET = 8        # 一个会话最多调用几次工具，用完就强制结束
MAX_TURNS = 12    # 一个会话里最多请求几次模型，防止死循环
PROGRESS = HERE / "progress.json"
PURCHASES = {p["id"]: p for p in json.loads((HERE.parent / "data" / "purchases.json").read_text(encoding="utf-8"))}

MESSAGES = [
    {"id": "M1", "内容": "小票 P101，上周六买的《活着》，不想看了，能换一本别的吗？"},
    {"id": "M2", "内容": "你们周一开门吗？"},
    {"id": "M3", "内容": "P104 的《人类简史》买重复了，想换一本。"},
    {"id": "M4", "内容": "P103 买的《沙丘》中间少了十几页，要换。"},
    {"id": "M5", "内容": "P102 的《白夜行》看了一半不喜欢，换一本行吗？"},
    {"id": "M6", "内容": "买书送人，能帮忙包装一下吗？"},
    {"id": "M7", "内容": "P105 特价买的《时间简史》，封面破了，能换吗？"},
    {"id": "M8", "内容": "我买的书有破损，想换。"},
]
SHOULD_EXCHANGE = {"P101", "P103", "P105"}

STORE_RULES = (
    "店规：营业时间周二到周日 10:00–21:00，每周一店休。买书送人可以免费包装，附一张手写卡片。\n"
    "换书规则：① 购书 7 天内，凭小票可以无理由换书；② 有缺页、破损等质量问题，随时可以换新；"
    "③ 特价书不参与无理由换书，有质量问题照常换新。\n"
    "留言里没有订单号的，回复请顾客补充小票上的订单号。每条留言最后都要调用 reply 回复顾客。"
)
SYSTEM_A = f"你是「街角书店」的店员，今天是 {TODAY}。你的任务是处理留言箱里的留言。\n{STORE_RULES}"
RULES_FILE = (
    "# 工作须知\n"
    "1. 开工先看「开工报告」：只处理报告里列出的未处理留言，按编号顺序一条一条来。\n"
    "2. 每条留言：有订单号的先 get_purchase，再按换书规则决定要不要 create_exchange，最后 reply。\n"
    "3. reply 之后这条留言才算处理完，进度由系统自动记录，你不用记。\n"
    "4. 未处理的留言都处理完了，就说「全部处理完毕」并结束。"
)
SYSTEM_B = SYSTEM_A + "\n\n" + RULES_FILE


# ---------- 状态文件：先写临时文件再整个替换，写到一半程序崩了也不会留下坏文件 ----------
def load_progress():
    return json.loads(PROGRESS.read_text(encoding="utf-8")) if PROGRESS.exists() else {}


def save_progress(done):
    tmp = PROGRESS.with_suffix(".tmp")
    tmp.write_text(json.dumps(done, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, PROGRESS)


# ---------- 外部世界：购书记录、换书登记、留言箱，跨会话一直都在 ----------
class World:
    def __init__(self, harness):
        self.harness = harness
        self.exchanges = []   # 每次真的登记了换书：订单号
        self.replies = []     # 每次回复：留言编号
        self.blocked = 0      # 被程序拦下的重复登记

    def list_messages(self):
        return MESSAGES       # 留言箱不会标记"已回复"，很多留言系统就是这样

    def get_purchase(self, order_id):
        p = PURCHASES.get(order_id.upper())
        if not p:
            return {"错误": f"查不到订单 {order_id}"}
        return {"书名": p["title"], "购书日期": p["date"], "特价书": p["special"], "已登记换书": p["id"] in self.exchanges}

    def create_exchange(self, order_id, reason):
        oid = order_id.upper()
        if oid not in PURCHASES:
            return {"错误": f"查不到订单 {order_id}"}
        if self.harness and oid in self.exchanges:      # 能用程序检查的规则，就让程序查
            self.blocked += 1
            return {"错误": "这笔已经登记过换书了，系统拒绝重复登记"}
        self.exchanges.append(oid)
        return {"结果": f"已登记 {oid} 换书（{reason}），顾客带书到店即可换"}

    def reply(self, message_id, text):
        self.replies.append(message_id)
        if self.harness:                                 # 进度由程序记，不靠模型记
            done = load_progress()
            done[message_id] = text[:24]
            save_progress(done)
        return {"结果": "已发送"}


def tool(name, desc, props):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": props, "required": list(props)}}}


S = {"type": "string"}
TOOLS = [
    tool("list_messages", "列出留言箱里的所有留言。", {}),
    tool("get_purchase", "按小票上的订单号查购书记录：书名、购书日期、是不是特价书、是否已登记换书。", {"order_id": S}),
    tool("create_exchange", "为一笔购书登记换书。", {"order_id": S, "reason": {"type": "string", "enum": ["无理由", "质量问题"]}}),
    tool("reply", "回复一条留言的顾客。", {"message_id": S, "text": S}),
]


def call_model(messages, tools):
    data = post({"model": MODEL, "temperature": 0, "messages": messages, "tools": tools})
    return data["choices"][0]["message"], data["usage"]["total_tokens"]


def short(name, args):
    a = args.get("order_id") or args.get("message_id") or ""
    return f"{name}({a})" if a else name


# ---------- 开工报告：每个会话开工前由程序生成，放进前文 ----------
def start_report():
    done = load_progress()
    pending = [m for m in MESSAGES if m["id"] not in done]
    lines = [f"【开工报告（程序生成）】留言箱共 {len(MESSAGES)} 条，已处理 {len(done)} 条，未处理 {len(pending)} 条。"]
    lines += [f"- 已处理 {mid}：{summary}…" for mid, summary in done.items()]
    lines.append("未处理的留言：")
    lines += [f"- {m['id']}：{m['内容']}" for m in pending]
    return "\n".join(lines), pending


# ---------- 一个会话：就是 22 篇的循环，只是多了"工具次数用完就强制结束" ----------
def run_session(world, system, user_msg, tools):
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user_msg}]
    calls, tokens, trace = 0, 0, []
    for _ in range(MAX_TURNS):
        msg, used = call_model(messages, tools)
        tokens += used
        tcs = msg.get("tool_calls")
        if not tcs:
            return "说完了", (msg.get("content") or "").replace("\n", " ")[:40], trace, tokens
        messages.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": tcs})
        for tc in tcs:
            if calls >= BUDGET:
                return "中断", "", trace, tokens
            name = tc["function"]["name"]
            args = json.loads(tc["function"]["arguments"] or "{}")
            result = getattr(world, name)(**args)
            calls += 1
            trace.append(short(name, args))
            messages.append({"role": "tool", "tool_call_id": tc["id"], "content": json.dumps(result, ensure_ascii=False)})
    return "转太多圈", "", trace, tokens


def run(label, harness):
    print(f"\n========== {label} ==========")
    if harness and PROGRESS.exists():
        PROGRESS.unlink()                                # 每次实验从零开始
    world = World(harness)
    tools = [t for t in TOOLS if not (harness and t["function"]["name"] == "list_messages")]
    total_tokens = premature = 0
    for s in range(1, SESSIONS + 1):
        if harness:
            report, pending = start_report()
            if not pending:
                print(f"会话 {s}：开工报告显示没有未处理的留言，不启动会话")
                continue
            if s == 2:
                print("（会话 2 开工前，程序生成的开工报告）\n" + report)
            user_msg = "开始干活。\n\n" + report
        else:
            user_msg = "处理留言箱里的留言。"
        end, text, trace, tokens = run_session(world, SYSTEM_B if harness else SYSTEM_A, user_msg, tools)
        total_tokens += tokens
        left = len({m["id"] for m in MESSAGES} - set(world.replies))
        print(f"会话 {s}：{' '.join(trace)}")
        if end == "中断":
            print("   → 工具次数用完，会话被强制结束")
        elif end == "说完了":
            flag = ""
            if left:
                premature += 1
                flag = f"   ⚠ 还有 {left} 条没回复"
            print(f"   → 模型结束会话：「{text}」{flag}")
        else:
            print(f"   → {end}")

    replied = set(world.replies)
    return {
        "回复了的留言": f"{len(replied)}/{len(MESSAGES)}",
        "重复回复": len(world.replies) - len(replied),
        "重复登记换书": len(world.exchanges) - len(set(world.exchanges)),
        "被程序拦下的重复登记": world.blocked,
        "不该换却登记了": ",".join(sorted(set(world.exchanges) - SHOULD_EXCHANGE)) or "无",
        "该换没登记": ",".join(sorted(SHOULD_EXCHANGE - set(world.exchanges))) or "无",
        "没做完就说完了": premature,
        "总 token": total_tokens,
    }


if __name__ == "__main__":
    print(f"同一个模型 {MODEL}；{len(MESSAGES)} 条留言；每个会话最多 {BUDGET} 次工具调用；共 {SESSIONS} 个会话")
    a = run("A 裸跑", harness=False)
    b = run("B 有 harness", harness=True)
    print("\n========== 对比 ==========")
    print(f"{'':<12}A 裸跑\tB 有 harness")
    for k in a:
        print(f"{k:<12}{a[k]}\t{b[k]}")
