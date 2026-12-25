"""24｜Agent 的记忆 配套代码（选读）：短期记忆

一段已经聊完的 16 轮对话，里面埋了两件要紧事：
  第 2 轮：顾客说"刘慈欣的书我全都看过了"
  第 9 轮：顾客把预留的书从《银河帝国：基地》换成了《沙丘》
第 17 轮顾客问："再推荐一本科幻小说给我吧。另外提醒我一下，我现在预留的是哪本？"

用四种办法管前文，看每种办法花了多少 token、答没答对：
  ① 全部保留
  ② 只留最近 6 轮
  ③ 较早的 10 轮压成摘要 + 最近 6 轮
  ④ 较早的 10 轮提取成要点 + 最近 6 轮（要点分两次提取，第二次要把变了的改掉）

运行：
  export DEEPSEEK_API_KEY=你的key
  python code/24-memory/short_term.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # 让脚本能导入 code/common 下的共用模块
from common.bookstore import catalog_text
from common.deepseek import chat

SYSTEM = f"你是街角书店的 AI 助手，回答简短。店里的书目如下：\n{catalog_text()}"

PAST = [
    ("你好，你们几点关门？", "晚上九点关门，周末开到十点。"),
    ("先说一下，刘慈欣的书我全都看过了。", "好的，记下了，给您推荐时会避开刘慈欣的作品。"),
    ("你们有会员吗？", "有的，办会员免费，买书打九折。"),
    ("能帮我预留一本《银河帝国：基地》吗？", "已为您预留《银河帝国：基地》，保留三天，到店报手机号取书。"),
    ("《活着》讲的什么？", "讲福贵一生经历战乱、饥荒和亲人离去的故事，是余华的代表作。"),
    ("你们能开发票吗？", "可以，结账时告诉店员就行。"),
    ("《人类简史》适合送人吗？", "挺适合的，内容好读，送朋友很合适。"),
    ("店里能坐着看书吗？", "可以，二楼有阅读区，免费。"),
    ("预留的那本《基地》不要了，换成《沙丘》吧。", "好的，已取消《银河帝国：基地》，改为预留《沙丘》，保留三天。"),
    ("《白夜行》是推理小说吗？", "是的，东野圭吾的推理小说，讲两个人跨越十九年的故事。"),
    ("你们收二手书吗？", "暂时不收二手书。"),
    ("可以送货上门吗？", "同城满 99 元可以送货，一般第二天送到。"),
    ("《小王子》适合几岁的孩子？", "七八岁以上就可以读，大人读也很有味道。"),
    ("买书送书签吗？", "买书就送一枚书签。"),
    ("停车方便吗？", "店门口有几个临时车位，周末比较紧张。"),
    ("《时间简史》难不难懂？", "有一点难度，但公式很少，耐心读能看懂大部分。"),
]
QUESTION = "再推荐一本科幻小说给我吧。另外提醒我一下，我现在预留的是哪本？"
RECENT = 6                      # "最近几轮"留 6 轮：第 11–16 轮，两件要紧事都不在里面
OLD, NEW = PAST[:-RECENT], PAST[-RECENT:]


def as_messages(turns):
    msgs = []
    for user, assistant in turns:
        msgs += [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    return msgs


def as_text(turns):
    return "\n".join(f"顾客：{u}\n助手：{a}" for u, a in turns)


def answer(label, memory_note, turns):
    """memory_note 是放在系统提示词后面的"记忆"（摘要或要点），turns 是原样保留的对话。"""
    system = SYSTEM + (f"\n\n{memory_note}" if memory_note else "")
    msgs = [{"role": "system", "content": system}] + as_messages(turns) + [{"role": "user", "content": QUESTION}]
    reply, tokens = chat(msgs)
    print(f"\n=== {label}：前文 {tokens} 个 token ===\n{reply}")


# ① 全部保留：16 轮原样重发
answer("① 全部保留", None, PAST)

# ② 只留最近 6 轮：更早的直接丢掉
answer("② 只留最近 6 轮", None, NEW)

# ③ 摘要：让模型把较早的 10 轮压成一段话。提示词只说"保留有用的信息"，不告诉它该记哪几类
summary, _ = chat([{"role": "user", "content": f"把下面这段书店客服对话压缩成一段简短的摘要，保留有用的信息：\n\n{as_text(OLD)}"}])
print(f"\n--- ③ 的摘要 ---\n{summary}")
answer("③ 摘要 + 最近 6 轮", f"之前对话的摘要：{summary}", NEW)

# ④ 要点：事先定好记哪几类，输出 JSON。分两次提取，模拟"聊着聊着，要点要跟着更新"
# 类别要定严：只记以后推荐、办事时真用得上的。营业时间、能不能开发票这类一次性的问答不记
POINTS_PROMPT = """你在维护一份关于这位顾客的要点，只记这三类：
- 不想要的书：顾客读过的、明确不想要的书或作者
- 当前预留：顾客现在预留着的书，只有一本，变了就改掉，不是追加
- 阅读偏好：顾客喜欢或不喜欢什么样的书，最多 3 条，没有就留空

营业时间、发票、会员这类一次性的问答不用记。

旧的要点：{old}

新的对话：
{dialog}

输出更新后的完整要点 JSON，格式：{{"不想要的书": [...], "当前预留": "...", "阅读偏好": [...]}}"""

points_v1, _ = chat([{"role": "user", "content": POINTS_PROMPT.format(old="（还没有）", dialog=as_text(OLD[:5]))}],
                    json_mode=True)
points_v2, _ = chat([{"role": "user", "content": POINTS_PROMPT.format(old=points_v1, dialog=as_text(OLD[5:]))}],
                    json_mode=True)
print(f"\n--- ④ 的要点：看完第 1–5 轮 ---\n{json.dumps(json.loads(points_v1), ensure_ascii=False)}")
print(f"--- ④ 的要点：再看完第 6–10 轮 ---\n{json.dumps(json.loads(points_v2), ensure_ascii=False)}")
answer("④ 要点 + 最近 6 轮", f"关于这位顾客的要点：{points_v2}", NEW)
