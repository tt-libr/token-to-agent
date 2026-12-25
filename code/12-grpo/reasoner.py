"""12 篇动手 1：同一道凑单题，DeepSeek 开思考和关思考各答一次。

deepseek-reasoner 和 deepseek-chat 背后是同一个模型，区别只是开不开思考。
开思考时，API 返回的 message 里多一个 reasoning_content（思考过程），
usage 里的 reasoning_tokens 是思考花掉的 token 数，同样计费。

标准答案不靠人算：程序把所有"3 本、类别各不相同"的组合穷举一遍。
运行：
  export DEEPSEEK_API_KEY=你的key
  python reasoner.py
"""
import itertools
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "common"))
from deepseek import post  # noqa: E402

HERE = os.path.dirname(__file__)
books = json.load(open(os.path.join(HERE, "..", "data", "books.json"), encoding="utf-8"))

# ---------- 1. 程序穷举，得出标准答案 ----------
combos = []
for trio in itertools.combinations(books, 3):
    if len({b["category"] for b in trio}) == 3:          # 类别各不相同
        total = sum(b["price"] for b in trio)
        if total <= 100:
            combos.append((total, [b["title"] for b in trio]))
best = max(t for t, _ in combos)
best_ways = [names for t, names in combos if t == best]
print(f"【程序穷举】符合条件的组合 {len(combos)} 种，最接近 100 元的总价 {best:g} 元，共 {len(best_ways)} 种挑法：")
for names in best_ways:
    print("  " + " + ".join(f"《{n}》" for n in names))

# ---------- 2. 同一道题，三种问法 ----------
book_list = "\n".join(f"《{b['title']}》 {b['category']} {b['price']:g} 元" for b in books)
QUESTION = ("店里有这些书：\n" + book_list + "\n\n"
            "顾客预算 100 元，想买 3 本类别各不相同的书，总价不超过 100 元、越接近 100 元越好。"
            "最接近的总价是多少？有几种挑法？分别是哪几本？")
# 规定最后一行的格式，程序才能判分（和 GRPO 训练时要求把答案放进 <answer> 一个道理）
FORMAT = "\n\n回答的最后一行请写成：答案：总价=X元；挑法=N种"
NO_STEPS = "\n\n直接给出答案，不要写任何推理过程。"


def judge(answer):
    """只认最后一个"答案："行，总价和挑法数都对才算对。"""
    found = re.findall(r"答案：总价=([\d.]+)元；挑法=(\d+)种", answer)
    if not found:
        return "错（没按格式写答案）"
    total, ways = found[-1]
    ok = float(total) == best and int(ways) == len(best_ways)
    return f"{'对' if ok else '错'}（它答：总价 {total} 元，{ways} 种）"


def show(text, head=300, tail=300):
    """回答太长就掐头去尾，中间省略。"""
    text = re.sub(r"\n{2,}", "\n", text.strip())
    if len(text) <= head + tail + 50:
        return text
    return f"{text[:head]}\n……（中间省略 {len(text) - head - tail} 字）……\n{text[-tail:]}"


# 回头检查时常出现的词，数一数思考过程里出现了几次
CHECK_WORDS = ["wait", "check", "verify", "double", "等等", "检查", "验证", "确认", "不对"]

# (标题, 模型, 提示词, 问几次)。关思考的两种各问 5 次，看答对几次，不靠一次碰运气
RUNS = [
    ("① 开思考", "deepseek-reasoner", QUESTION + FORMAT, 1),
    ("② 关思考", "deepseek-chat", QUESTION + FORMAT, 5),
    ("③ 关思考，不许写过程", "deepseek-chat", QUESTION + NO_STEPS + FORMAT, 5),
    ("④ 开思考，问一道简单题", "deepseek-reasoner", "1 加 1 等于几？", 1),
]
for label, model, prompt, times in RUNS:
    print(f"\n========== {label}（{model}）==========")
    for i in range(times):
        # 不设 temperature，用服务端默认值：每次抽签不同，问 5 次才有意义
        data = post({"model": model, "messages": [{"role": "user", "content": prompt}]})
        msg, usage = data["choices"][0]["message"], data["usage"]
        thinking = msg.get("reasoning_content") or ""
        think_n = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)
        verdict = "" if label.startswith("④") else f"　判分：{judge(msg['content'])}"
        print(f"第 {i + 1} 次　思考 token：{think_n}　回答 token：{usage['completion_tokens'] - think_n}{verdict}")
        if i > 0:
            continue                      # 只展开第 1 次的内容
        if thinking:
            low = thinking.lower()
            hits = {w: low.count(w) for w in CHECK_WORDS if low.count(w)}
            if hits:
                print(f"思考过程里的检查用词：{hits}")
            print("--- 思考过程 ---")
            print(show(thinking, 400, 200))
            waits = [ln.strip() for ln in thinking.split("\n") if "wait" in ln.lower()][:2]
            if waits:
                print("--- 思考过程里带 wait 的句子 ---")
                print("\n".join(w[:200] for w in waits))
        print("--- 回答 ---")
        print(show(msg["content"]))
