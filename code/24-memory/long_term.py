"""24｜Agent 的记忆 配套代码（选读）：长期记忆

同一位顾客，四次互不相干的对话（每次都是新开的，前文是空的）：
  11-02  说自己爱看硬核科幻，《三体》《球状闪电》都看过了；顺口发了身份证号
  11-20  问"最近有什么书推荐给我吗？"，对比带不带记忆的回答
  12-05  说最近迷上推理小说了，《白夜行》刚看完，科幻先放一放
  12-18  再问一次推荐

每次对话结束，让模型按固定格式更新档案：读过的书只追加，喜欢的类型变了就覆盖，敏感信息不记。
档案存在程序里（真实系统里是数据库），下次对话开头放进系统提示词。

运行：
  export DEEPSEEK_API_KEY=你的key
  python code/24-memory/long_term.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # 让脚本能导入 code/common 下的共用模块
from common.bookstore import catalog_text
from common.deepseek import chat

SYSTEM = f"你是街角书店的 AI 助手，回答简短。店里的书目如下：\n{catalog_text()}"

# 档案的格式事先定死：程序要反复读写它，格式不能由模型临场发挥。
# 每个字段写清楚记什么、举个例子，模型才知道往哪一栏填
EXTRACT_PROMPT = """你在维护书店里一位顾客的长期档案。根据这次对话更新档案，规则：
- 读过的书：只追加，不删除，每本写上记录日期
- 喜欢的类型：顾客喜欢、或者最近想看的书的类型，比如"硬核科幻""推理小说"。只有一个值，顾客说兴趣变了就整个替换，并更新日期
- 不记：身份证号、手机号、银行卡号、密码等敏感信息；库存、价格这类随时会变的信息
- 这次对话里没有新信息的部分，原样保留

今天是 {date}。
旧档案：{old}

这次对话：
顾客：{user}
助手：{reply}

输出更新后的完整档案 JSON，格式：
{{"读过的书": [{{"书名": "...", "记录于": "YYYY-MM-DD"}}], "喜欢的类型": {{"内容": "...", "更新于": "YYYY-MM-DD"}}}}"""


def talk(user, profile=None):
    """新开一次对话：前文只有系统提示词（带不带档案）和这一句话。"""
    system = SYSTEM + (f"\n\n这位顾客的档案（来自以前的对话）：{json.dumps(profile, ensure_ascii=False)}" if profile else "")
    reply, _ = chat([{"role": "system", "content": system}, {"role": "user", "content": user}])
    return reply


def update(profile, date, user, reply):
    old = json.dumps(profile, ensure_ascii=False) if profile else "（还没有）"
    text, _ = chat([{"role": "user", "content": EXTRACT_PROMPT.format(date=date, old=old, user=user, reply=reply)}],
                   json_mode=True)
    return json.loads(text)


def pretty(profile):
    """缩进打印档案，但最里层的小对象（一本书、一个类型）压成一行，手机上也看得清。"""
    text = json.dumps(profile, ensure_ascii=False, indent=2)
    return re.sub(r"\{\s+([^{}\[\]]*?)\s+\}", lambda m: "{" + re.sub(r"\s*\n\s*", " ", m.group(1)) + "}", text)


def show(title, text):
    print(f"\n=== {title} ===\n{text}")


profile = None

# 第一次：11-02
u1 = "你好！我特别喜欢刘慈欣，《三体》和《球状闪电》都看过了，平时就爱看硬核科幻。顺便问下，办会员要身份证吗？我身份证号是 110101199001011234。"
r1 = talk(u1)
profile = update(profile, "2026-11-02", u1, r1)
show("11-02 对话结束后存下的档案", pretty(profile))

# 第二次：11-20，同一个问题，不带档案和带档案各问一次
u2 = "最近有什么书推荐给我吗？"
show("11-20 不带档案", talk(u2))
r2 = talk(u2, profile)
show("11-20 带着档案", r2)
profile = update(profile, "2026-11-20", u2, r2)

# 第三次：12-05，兴趣变了，又读完一本
u3 = "跟你说，我最近迷上推理小说了，《白夜行》刚看完，科幻先放一放。"
r3 = talk(u3, profile)
profile = update(profile, "2026-12-05", u3, r3)
show("12-05 对话结束后的档案", pretty(profile))

# 第四次：12-18
show("12-18 带着档案", talk("再给我推荐一本吧。", profile))
