"""13 篇动手第 1 步：让 DeepSeek 合成一批书店客服对话，当作 SFT 数据（09 篇说的合成数据）。

生成结果已经存在 bookstore_sft.json 里，读者不用重跑也能直接训练；重跑会得到另一批对话。
程序筛完留下 96 条，我又逐条看了一遍推荐的书，人工删掉 10 条书名查不到、不完整或不贴切的，剩 86 条。
运行：
  export DEEPSEEK_API_KEY=你的key
  python make_data.py
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "common"))
from deepseek import post  # noqa: E402

HERE = os.path.dirname(__file__)
ENDING = "要不要我帮您看看店里有没有货？"
# 留给测试用的书：训练数据里不许出现"像《X》这样"问的是它们，才看得出模型学到的是规律
TEST_BOOKS = ["三体", "白夜行", "活着", "小王子"]

THEMES = [
    "顾客说出一本喜欢的书，问有没有类似的，句式像「有没有像《某本书》这样的某类小说？」，每条换一本不同的书、不同的类型",
    "顾客说出一位喜欢的作者或一本读过的书，想找风格接近的，句式自由",
    "顾客给特定的人挑书：孩子、父母、朋友、同事，说清对方的年龄或爱好",
    "顾客按场景或心情找书：通勤路上、睡前、失恋、想放松、想学点东西",
    "顾客想入门某个领域：历史、推理、科普、哲学、经济、心理学",
]

RULES = f"""你是一家街角书店的店员。请编写 20 条顾客和店员的一问一答，主题：{{theme}}。
店员的回答必须遵守：
1. 先给出 1～2 本具体的书名（用《》括起来），每本用一句话说清为什么适合他；
2. 绝不推荐顾客已经提到的那本书；
3. 只推荐真实存在、作者明确的书，不要编造；
4. 口吻亲切简洁，整段 40～90 个字；
5. 最后一句固定写：{ENDING}
另外，顾客提到的书不能是这几本：{"、".join("《" + b + "》" for b in TEST_BOOKS)}。
只输出 JSON：{{{{"pairs": [{{{{"question": "...", "answer": "..."}}}}, ...]}}}}"""


def ok(q, a):
    """筛掉不合格的：结尾不对、太长太短、推荐了顾客说出口的书、碰到测试用书。"""
    if not a.endswith(ENDING) or not 30 <= len(a) <= 130:
        return False
    asked = re.findall(r"《(.+?)》", q)
    recommended = re.findall(r"《(.+?)》", a)
    if not recommended or set(asked) & set(recommended):
        return False
    return not any(b in q for b in TEST_BOOKS)


pairs, seen = [], set()
for theme in THEMES:
    data = post({"model": "deepseek-chat", "temperature": 1.0, "response_format": {"type": "json_object"},
                 "messages": [{"role": "user", "content": RULES.format(theme=theme)}]})
    got = json.loads(data["choices"][0]["message"]["content"])["pairs"]
    kept = [p for p in got if ok(p["question"], p["answer"]) and p["question"] not in seen]
    seen.update(p["question"] for p in kept)
    pairs += kept
    print(f"{theme[:16]}……　生成 {len(got)} 条，留下 {len(kept)} 条")

json.dump(pairs, open(os.path.join(HERE, "bookstore_sft.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"\n一共 {len(pairs)} 条，存进 bookstore_sft.json。前 3 条：")
for p in pairs[:3]:
    print(f"问：{p['question']}\n答：{p['answer']}\n")
