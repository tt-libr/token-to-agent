"""书店助手的三个工具：给模型看的说明（JSON Schema），和程序这边真正干活的函数。

19 篇的两个实验共用这一份。真实项目里，这些函数是去查库存系统、预订系统；这里用 books.json、
reservations.json 代替。注意"顾客是谁"不在任何参数里：由程序从登录信息里拿，不让模型填。
"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
BOOKS = {b["title"]: b for b in json.loads((DATA / "books.json").read_text(encoding="utf-8"))}
# 实时库存：books.json 是 17 篇建资料柜时的数，今天上午《三体》又卖掉了 2 本。
# 资料柜里的库存会过时，这正是要用工具实时查的原因。
for title, sold in {"三体": 2}.items():
    BOOKS[title]["stock"] -= sold
RESERVATIONS = {r["id"]: r for r in json.loads((DATA / "reservations.json").read_text(encoding="utf-8"))}
CURRENT_CUSTOMER = "C001"   # 登录信息：当前在聊天的是哪位顾客（程序定，不让模型填）
HOLDS = []                  # 留书记录

TOOLS = [
    {"type": "function", "function": {
        "name": "get_stock",
        "description": "查询一本书现在的价格和库存（实时数据）。顾客问还有没有、还剩几本、多少钱时用。",
        "parameters": {"type": "object",
                       "properties": {"title": {"type": "string", "description": "书名，不带书名号，比如 三体"}},
                       "required": ["title"]}}},
    {"type": "function", "function": {
        "name": "get_reservation",
        "description": "按预订号查询预订的书到没到店。预订号在预订成功的短信里，形如 Y0012；顾客没给就先问顾客，不要猜。",
        "parameters": {"type": "object",
                       "properties": {"reservation_id": {"type": "string", "description": "预订号，比如 Y0012"}},
                       "required": ["reservation_id"]}}},
    {"type": "function", "function": {
        "name": "hold_book",
        "description": "帮顾客把一本店里有货的书先留着，保留到第二天打烊。会改库存，程序执行前会先请顾客确认。",
        "parameters": {"type": "object",
                       "properties": {"title": {"type": "string", "description": "书名，不带书名号，比如 球状闪电"}},
                       "required": ["title"]}}},
]


def get_stock(title):
    b = BOOKS.get(title.strip("《》"))
    if not b:
        return {"错误": f"店里没有《{title}》这本书。请告诉顾客店里没有，可以帮他预订。"}
    return {"书名": b["title"], "价格": f"{b['price']:g} 元", "库存": f"{b['stock']} 本"}


def get_reservation(reservation_id):
    r = RESERVATIONS.get(reservation_id.upper())
    if not r:
        return {"错误": f"预订号 {reservation_id} 不存在。请向顾客确认预订号，预订号在预订成功的短信里。"}
    if r["customer"] != CURRENT_CUSTOMER:   # 程序把关：只能查自己的预订
        return {"错误": "这个预订号不是当前顾客的，不能查询。"}
    return {"预订号": r["id"], "书名": r["title"], "状态": r["status"], "说明": r["note"]}


def hold_book(title):
    b = BOOKS.get(title.strip("《》"))
    if not b:
        return {"错误": f"店里没有《{title}》这本书，留不了。"}
    if b["stock"] <= 0:
        return {"错误": f"《{b['title']}》现在没货，留不了。可以帮顾客预订。"}
    b["stock"] -= 1
    HOLDS.append((CURRENT_CUSTOMER, b["title"]))
    return {"结果": f"已为顾客留好一本《{b['title']}》，保留到明天打烊", "剩余库存": f"{b['stock']} 本"}


FUNCTIONS = {"get_stock": get_stock, "get_reservation": get_reservation, "hold_book": hold_book}
NEEDS_CONFIRM = {"hold_book"}   # 会改数据的工具：执行前先请顾客确认


def run_tool(name, arguments):
    """程序检查申请单，再真正去执行。arguments 是模型写的一段 JSON 字符串，可能写坏、可能缺参数。"""
    fn = FUNCTIONS.get(name)
    if fn is None:
        return {"错误": f"没有叫 {name} 的工具。"}
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else arguments
        return fn(**args)
    except (json.JSONDecodeError, TypeError) as e:
        return {"错误": f"参数不对：{arguments}（{e}）"}
