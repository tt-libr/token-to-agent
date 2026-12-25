"""01｜预测下一个 token 配套代码（选读）：看一个真实的大模型怎么一个 token 一个 token 地写

让 DeepSeek 扮演街角书店的助手，回答顾客那句话：
  1. "写一个 token → 接到前文后面 → 再写下一个"这个循环由我们自己的程序来做：
     每一轮只让模型给出下一个 token 的可能性表（前 3 名），程序挑第一名接到后面，直到挑中〔结束〕
  2. 按可能性抽签，同一个问题生成 3 次，看回答是不是每次都不一样

运行：export DEEPSEEK_API_KEY=你的key
      python code/01-next-token/next_token.py
只用 Python 标准库，不用装任何包。第 1 部分要请求一百多次，每次只生成 1 个 token，费用不到一分钱。

注意：服务端每次计算会有细微出入，你跑出来的百分比、甚至个别措辞会和文章里略有不同，但过程是一样的。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # 让脚本能导入 code/common 下的共用模块
from common.deepseek import MODEL, chat, post

MESSAGES = [
    {"role": "system", "content": "你是街角书店的 AI 助手，回答简短，不用 Markdown 格式。"},
    {"role": "user", "content": "有没有像《三体》这样的科幻小说？"},
]


def is_end(token):
    """DeepSeek 的结束符叫 <｜end▁of▁sentence｜>，它在可能性表里出现时就表示"可以说完了"。"""
    return "end▁of▁sentence" in token


def show(token):
    """把一个 token 显示成人能看懂的样子：结束符写成〔结束〕，换行写成 ⏎。"""
    return "〔结束〕" if is_end(token) else token.replace("\n", "⏎")


def next_token_table(written):
    """问模型：前文后面已经写了 written，下一个 token 的可能性表前 3 名是什么。

    用的是 DeepSeek 的"前缀续写"：把已经写好的部分作为一条 prefix 助手消息发过去，让模型只往后写 1 个 token。
    temperature 用 1：API 返回的可能性会按 temperature 调整，设成 0 时会被压成"第一名 100%、其余 0%"，
    设成 1 看到的才是模型原本算出来的可能性。挑哪个由下面的程序决定，和这里的 temperature 无关。
    """
    messages = list(MESSAGES)
    if written:
        messages.append({"role": "assistant", "content": written, "prefix": True})
    body = {"model": MODEL, "messages": messages, "max_tokens": 1,
            "temperature": 1, "logprobs": True, "top_logprobs": 3}
    for _ in range(5):
        data = post(body, beta=True)
        content = (data["choices"][0].get("logprobs") or {}).get("content") or []
        if content:
            top = content[0]["top_logprobs"]
            return [(t["token"], math.exp(t["logprob"])) for t in top]    # logprob 是可能性取对数，exp 换回百分比
        # 服务端这一次自己抽中的是结束符时，API 不返回可能性表。偶尔抽中一次不说明什么，再问一次；
        # 连续 5 次都抽中结束符，说明它的可能性已经压倒其他所有 token，就当作这一轮挑中了〔结束〕
    return None


# ===== 1. 每次都挑第一名，一轮一轮地看 =====
print("=== 1. 每次都挑第一名：每一轮的可能性表（前 3 名） ===")
written = ""
for step in range(1, 201):                                # 最多写 200 个 token，防止停不下来
    table = next_token_table(written)
    if table is None:
        print(f"第 {step:>3} 轮   模型直接给出〔结束〕，不再返回可能性表   → 挑中「〔结束〕」")
        break
    choice = table[0][0]                                  # 挑第一名
    cells = "   ".join(f"{show(tok)} {p:.0%}" for tok, p in table)
    print(f"第 {step:>3} 轮   {cells}   → 挑中「{show(choice)}」")
    if is_end(choice):                                    # 挑中结束符就停
        break
    written += choice                                     # 接到前文后面，下一轮接着猜

print(f"\n完整回答：\n{written}")

# ===== 2. 按可能性抽签，同一个问题生成 3 次 =====
# temperature=1：按模型算出来的可能性原样抽签（第 15 篇讲 temperature）
print("\n=== 2. 按可能性抽签：同一个问题生成 3 次 ===")
for i in (1, 2, 3):
    answer, _ = chat(MESSAGES, temperature=1)
    print(f"\n第 {i} 次：\n{answer}")
