"""22 篇用的工具：在 19 篇的三个工具（查库存、查预订、留书）上，再加一个"查快递"。

26 篇（Agent 怎么评估）也会用到这一份。reset() 把库存、留书记录恢复原样，
每个任务开始前调一次，前一个任务留的书不会影响后一个。
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "19-function-calling"))
import bookstore_tools as bt  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data"
SHIPMENTS = {s["tracking_no"]: s for s in json.loads((DATA / "shipments.json").read_text(encoding="utf-8"))}

# 留书的描述改一句：19 篇写的"程序执行前会先请顾客确认"，模型会理解成"我得先问顾客"，
# 于是顾客说了"直接留"它还要再问一遍。这里写明：你直接申请，确认由程序来做
HOLD = copy.deepcopy(next(t for t in bt.TOOLS if t["function"]["name"] == "hold_book"))
HOLD["function"]["description"] = ("帮顾客把一本店里有货的书先留着，保留到第二天打烊。会改库存。"
                                   "顾客要留就直接申请，执行前程序会替你向顾客确认，你不用自己再问。")
TOOLS = [t for t in bt.TOOLS if t["function"]["name"] == "get_reservation"] + [HOLD] + [
    {"type": "function", "function": {
        "name": "get_shipment",
        "description": "按预订号查询这本书的快递物流。预订记录里写着「到店日期以快递为准」时用。",
        "parameters": {"type": "object",
                       "properties": {"reservation_id": {"type": "string", "description": "预订号，比如 Y0012"}},
                       "required": ["reservation_id"]}}},
    next(t for t in bt.TOOLS if t["function"]["name"] == "get_stock"),
]


def get_shipment(reservation_id):
    # 参数是顾客说过的预订号，快递单号由程序去预订记录里找：不让模型抄一个单号来填（20 篇）
    r = bt.RESERVATIONS.get(reservation_id.upper())
    if not r:
        return {"错误": f"预订号 {reservation_id} 不存在。请向顾客确认预订号。"}
    if r["customer"] != bt.CURRENT_CUSTOMER:            # 程序把关：只能查自己的
        return {"错误": "这个预订号不是当前顾客的，不能查询。"}
    if "tracking_no" not in r:
        return {"说明": "这个预订没有单独的快递信息，以预订记录里的预计到店日期为准。"}
    s = SHIPMENTS[r["tracking_no"]]
    if s["status"] == "查询超时":                     # 查询失败：如实说"没查到"，别让模型当成"还没发货"
        return {"错误": "快递公司系统暂时没有响应，这次没查到物流状态。可以稍后再查，或请顾客留意短信通知。"}
    return {"快递单号": s["tracking_no"], "状态": s["status"], "说明": s["note"]}


FUNCTIONS = {**bt.FUNCTIONS, "get_shipment": get_shipment}
NEEDS_CONFIRM = bt.NEEDS_CONFIRM
_ORIGINAL = copy.deepcopy({k: v["stock"] for k, v in bt.BOOKS.items()})


def reset(customer):
    """每个任务开始前：库存、留书记录恢复原样，换成这次的顾客（顾客是谁由程序定，不让模型填）。"""
    for k, stock in _ORIGINAL.items():
        bt.BOOKS[k]["stock"] = stock
    bt.HOLDS.clear()
    bt.CURRENT_CUSTOMER = customer


def run_tool(name, arguments):
    fn = FUNCTIONS.get(name)
    if fn is None:
        return {"错误": f"没有叫 {name} 的工具。"}
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else arguments
        return fn(**args)
    except (json.JSONDecodeError, TypeError) as e:
        return {"错误": f"参数不对：{arguments}（{e}）"}


def holds():
    return list(bt.HOLDS)
