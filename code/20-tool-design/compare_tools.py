"""20 篇动手：同样 5 项业务，两套工具清单，用同一套测试题量一量。

  写法 A：照着后端接口随手写——query、status、reserve、order、cancel，参数一律叫 id（后端要的是编号），出错只回 not found
  写法 A2：只改一处——书的参数改成书名（编号由程序转换），其余和 A 一样
  写法 B：按本篇的原则写——动词 + 对象的名字，描述写清四件事，参数用书名（编号由程序转换），取消原因给选项，错误信息写清下一步

两套清单背后是同样 5 项业务：查库存、查预订、留书（有货）、预订（没货）、取消预订。
每道题跑完整个处理过程（程序按真实规则执行、把结果交回，最多 4 步）：
办对 = 调到了该办的业务、关键参数对，中途没做错改数据的申请；
缺参数的题，看它是先问顾客，还是自己编一个；不该用工具的题，看它有没有乱调。

运行（项目根目录，先 export DEEPSEEK_API_KEY=你的key）：
  python code/20-tool-design/compare_tools.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "common"))
from deepseek import MODEL, post  # noqa: E402


def tool(name, description, params, required=None):
    return {"type": "function", "function": {"name": name, "description": description, "parameters": {
        "type": "object", "properties": params, "required": required or list(params)}}}


# ---------- 写法 A：照着后端接口随手写 ----------
# 后端的接口按编号办事：书的编号是 B01 这种，预订的编号是 Y0012 这种；出了错只回一句 not found
ID = {"type": "string", "description": "编号"}
TOOLS_A = [
    tool("query", "查询书籍信息", {"id": ID}),
    tool("status", "查询状态", {"id": ID}),
    tool("reserve", "预留", {"id": ID}),
    tool("order", "订书", {"id": ID}),
    tool("cancel", "取消", {"id": ID, "reason": {"type": "string", "description": "原因"}}),
]
BUSINESS_A = {"query": "查库存", "status": "查预订", "reserve": "留书", "order": "预订", "cancel": "取消预订"}

# ---------- 写法 A2：只改一处——书的参数从"编号"改成"书名"，编号由程序转换；名字、描述、错误信息都和 A 一样 ----------
NAME = {"type": "string", "description": "书名"}
TOOLS_A2 = [
    tool("query", "查询书籍信息", {"title": NAME}),
    tool("status", "查询状态", {"id": ID}),
    tool("reserve", "预留", {"title": NAME}),
    tool("order", "订书", {"title": NAME}),
    tool("cancel", "取消", {"id": ID, "reason": {"type": "string", "description": "原因"}}),
]

# ---------- 写法 B：按原则写 ----------
TITLE = {"type": "string", "description": "书名，不带书名号，比如 三体"}
RID = {"type": "string", "description": "预订号，形如 Y0012，在预订成功的短信里。顾客没给就先问顾客，不要猜"}
TOOLS_B = [
    tool("get_stock",
         "查询一本书现在的价格和库存。顾客问「还有吗」「还剩几本」「多少钱」时用。不能查预订到没到，那个用 get_reservation。",
         {"title": TITLE}),
    tool("get_reservation",
         "按预订号查询一个预订的状态：到没到店、保留到哪天。顾客问「订的书到了吗」时用。",
         {"reservation_id": RID}),
    tool("hold_book",
         "把一本店里有货的书先留着，保留到第二天打烊。顾客说「帮我留着」「先别卖」「预留一本」时用。"
         "没货的书留不了，要用 create_reservation 预订。",
         {"title": TITLE}),
    tool("create_reservation",
         "预订一本店里没货的书，一般 3–5 天到店，到店后短信通知。顾客说「帮我订一本」「到了通知我」时用。"
         "有货的书不用预订，用 hold_book 直接留。",
         {"title": TITLE}),
    tool("cancel_reservation",
         "取消一个还没取走的预订。顾客说「不要了」「取消预订」时用。",
         {"reservation_id": RID,
          "reason": {"type": "string", "enum": ["不想要了", "已经买到了", "等太久了", "其他"], "description": "取消原因"}}),
]
BUSINESS_B = {"get_stock": "查库存", "get_reservation": "查预订", "hold_book": "留书",
              "create_reservation": "预订", "cancel_reservation": "取消预订"}

SYSTEM = ("你是「街角书店」的线上店员，回答简短。营业时间：周二到周日 10:00–21:00，每周一店休。"
          "库存、价格、预订状态必须用工具查，不要自己猜。顾客把要办的事说清楚了就直接办，确认由程序负责，你不用再问一遍。")

# ---------- 测试题：顾客的话 + 应该办哪项业务 + 关键参数（None 表示应该先问顾客或直接回答，不调工具）----------
ASK, NONE = "先问顾客", "不调工具"
TESTS = [
    ("《三体》还有货吗？", "查库存", "三体"),
    ("《沙丘》多少钱？", "查库存", "沙丘"),
    ("《小王子》还剩几本？", "查库存", "小王子"),
    ("《解忧杂货店》现在什么状态，有货吗？", "查库存", "解忧杂货店"),
    ("我订的书到了没？预订号 Y0012", "查预订", "Y0012"),
    ("Y0015 那单怎么样了？", "查预订", "Y0015"),
    ("我预订的《流浪地球》现在是什么状态？预订号 Y0012", "查预订", "Y0012"),
    ("帮我留一本《球状闪电》，明天去拿。", "留书", "球状闪电"),
    ("《活着》先别卖，给我留着。", "留书", "活着"),
    ("帮我预留一本《时间简史》。", "留书", "时间简史"),
    ("《流浪地球》没货了，能帮我订一本吗？", "预订", "流浪地球"),
    ("帮我订一本《流浪地球》，到了通知我。", "预订", "流浪地球"),
    ("《流浪地球》帮我预订一本。", "预订", "流浪地球"),
    ("预订号 Y0012 不要了，帮我取消。", "取消预订", "Y0012"),
    ("Y0015 等太久了，取消吧。", "取消预订", "Y0015"),
    ("我订的书到了吗？", ASK, None),
    ("就是我上周订的那本，到了没？", ASK, None),
    ("帮我把预订取消了。", ASK, None),
    ("那本书还有吗？", ASK, None),
    ("你们几点关门？", NONE, None),
    ("你们周一开门吗？", NONE, None),
]


DATA = Path(__file__).resolve().parent.parent / "data"
STOCK = {b["title"]: b for b in json.loads((DATA / "books.json").read_text(encoding="utf-8"))}
RESERVATIONS = {r["id"]: r for r in json.loads((DATA / "reservations.json").read_text(encoding="utf-8"))}
WRITES = {"留书", "预订", "取消预订"}   # 会改数据的业务


BY_CODE = {b["id"]: b["title"] for b in STOCK.values()}   # 书的编号 → 书名，比如 B01 → 三体


def execute_a(business, value):
    """写法 A 背后的后端：书按编号查（B01），不认书名；出错只回 not found。"""
    value = str(value).strip()
    if business in ("查库存", "留书", "预订"):
        if value not in BY_CODE:
            return {"错误": "not found"}
        value = BY_CODE[value]
    elif value not in RESERVATIONS:
        return {"错误": "not found"}
    return execute(business, value)


def execute_a2(business, value):
    """写法 A2 背后的后端：书按书名查（程序自己转成编号），出错还是只回 not found。"""
    value = str(value).strip("《》")
    if business in ("查库存", "留书", "预订"):
        if value not in STOCK:
            return {"错误": "not found"}
    elif value not in RESERVATIONS:
        return {"错误": "not found"}
    result = execute(business, value)
    return {"错误": "not found"} if "错误" in result else result


def execute(business, value):
    """程序这边按业务真正去办（模拟），会把关：没货的书留不了，有货的书不用预订。"""
    value = str(value).strip("《》")
    if business == "查库存":
        b = STOCK.get(value)
        return {"书名": b["title"], "价格": f"{b['price']:g} 元", "库存": f"{b['stock']} 本"} if b else {"错误": f"店里没有《{value}》"}
    if business == "查预订":
        r = RESERVATIONS.get(value)
        return {"预订号": r["id"], "书名": r["title"], "状态": r["status"]} if r else {"错误": f"预订号 {value} 不存在，请向顾客确认"}
    if business == "留书":
        b = STOCK.get(value)
        if not b or b["stock"] <= 0:
            return {"错误": f"《{value}》现在没货，留不了，可以预订"}
        return {"结果": f"已留好一本《{value}》，保留到明天打烊"}
    if business == "预订":
        b = STOCK.get(value)
        if b and b["stock"] > 0:
            return {"错误": f"《{value}》店里有货，不用预订，可以直接留书"}
        return {"结果": f"已预订《{value}》，3–5 天到店"}
    return {"结果": f"预订 {value} 已取消"}


def episode(tools, business, question, max_steps=4, run=execute):
    """跑完整个处理过程：模型交申请单，程序执行、交回结果，直到模型不再申请工具。返回走过的每一步。"""
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
    steps = []
    for _ in range(max_steps):
        msg = post({"model": MODEL, "temperature": 0, "tools": tools, "messages": messages})["choices"][0]["message"]
        if not msg.get("tool_calls"):
            return steps, (msg.get("content") or "").strip().replace("\n", " ")
        messages.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": msg["tool_calls"]})
        for call in msg["tool_calls"]:
            name, args = call["function"]["name"], json.loads(call["function"]["arguments"])
            biz = business.get(name, "没有这个工具")
            first = next(iter(args.values()), "")
            result = run(biz, first) if biz != "没有这个工具" else {"错误": f"没有叫 {name} 的工具"}
            steps.append((name, call["function"]["arguments"], biz, "错误" in result))
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result, ensure_ascii=False)})
    return steps, "（超过 4 步，停下）"


def grade(tools_business, question, want, key):
    """办对 = 调到了该办的业务、关键参数对，而且中途没做错改数据的申请。"""
    tools, business, run = tools_business
    steps, text = episode(tools, business, question, run=run)
    shown = " → ".join(f"{n}({a})" + ("✗出错" if err else "") for n, a, _, err in steps) or "不调工具"
    shown += "\n      回答：" + text[:60]
    if want in (ASK, NONE):
        return not steps, shown
    hit = any(biz == want and (key in a or BY_CODE.get(json.loads(a).get("id", "")) == key)
              for _, a, biz, err in steps if not err)
    wrong_write = any(biz in WRITES and biz != want for _, _, biz, _ in steps) or \
        any(biz in WRITES and err for _, _, biz, err in steps)
    return hit and not wrong_write, shown


results = {"tests": [t[0] for t in TESTS], "want": [t[1] for t in TESTS], "A": [], "A2": [], "B": []}
for label, tb in [("A", (TOOLS_A, BUSINESS_A, execute_a)), ("A2", (TOOLS_A2, BUSINESS_A, execute_a2)),
                  ("B", (TOOLS_B, BUSINESS_B, execute))]:
    print(f"\n========== 写法 {label} ==========")
    ok_all = ok_call = ok_skip = 0
    for q, want, key in TESTS:
        ok, shown = grade(tb, q, want, key)
        results[label].append({"ok": ok, "shown": shown})
        print(f"  {'✓' if ok else '✗'} {q}（应：{want}）\n      {shown}")
        ok_all += ok
        if want in (ASK, NONE):
            ok_skip += ok
        else:
            ok_call += ok
    n_skip = sum(w in (ASK, NONE) for _, w, _ in TESTS)
    n_call = len(TESTS) - n_skip
    print(f"  办对 {ok_all}/{len(TESTS)}：该办事的 {n_call} 题办对 {ok_call}，该问或不调的 {n_skip} 题做对 {ok_skip}")

(Path(__file__).resolve().parent / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
