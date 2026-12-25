"""08｜KV 缓存 配套代码（选读）：看 DeepSeek 的上下文缓存有没有命中

书店助手每次请求，开头都是同一段系统提示词（店规 + 书目 + 简介）。连发三次：
  1. 第一次问
  2. 同样的系统提示词，换个问题再问：开头那段应该命中缓存
  3. 系统提示词开头改一个字，再问：后面整段都对不上，缓存失效
命中多少个 token，看 API 返回的 usage.prompt_cache_hit_tokens（服务端真实统计的数）。

不用装任何包。运行前先设置 API key：
  export DEEPSEEK_API_KEY=你的key
  python code/08-kv-cache/prompt_cache.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.bookstore import catalog_text, load_books  # noqa: E402
from common.deepseek import MODEL, post  # noqa: E402

RULES = """你是街角书店的店员助手。规则：
- 只推荐店里有货的书，回答控制在两句话以内
- 价格、库存以下面的书目为准，不要编
- 营业时间：每天上午十点到晚上九点，周末开到十点
- 会员免费办理，买书打九折"""
INTROS = "\n".join(f"《{b['title']}》：{b['intro']}" for b in load_books())
SYSTEM = f"{RULES}\n\n书目：\n{catalog_text()}\n\n简介：\n{INTROS}"


def ask(system, question):
    start = time.time()
    data = post({"model": MODEL, "temperature": 0, "max_tokens": 80,
                 "messages": [{"role": "system", "content": system}, {"role": "user", "content": question}]})
    u = data["usage"]
    print(f"前文 {u['prompt_tokens']} 个 token：命中缓存 {u['prompt_cache_hit_tokens']} 个，"
          f"没命中 {u['prompt_cache_miss_tokens']} 个，用时 {time.time() - start:.1f} 秒")
    print("回答：" + data["choices"][0]["message"]["content"].strip().replace("\n", " "))


print("=== 第 1 次：有没有像《三体》这样的科幻小说？ ===")
ask(SYSTEM, "有没有像《三体》这样的科幻小说？")
time.sleep(10)                    # 服务端建缓存要几秒钟

print("\n=== 第 2 次：系统提示词不变，换个问题 ===")
ask(SYSTEM, "《活着》多少钱？还有货吗？")
time.sleep(10)

print("\n=== 第 3 次：系统提示词开头的「你」改成「您」，问题和第 2 次一样 ===")
ask("您" + SYSTEM[1:], "《活着》多少钱？还有货吗？")
