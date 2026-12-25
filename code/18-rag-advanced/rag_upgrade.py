"""18 篇动手：把 17 篇的最小 RAG 一步步升级，每加一招，都用同一套测试题量一次。

资料柜：12 本书 + 10 条店铺规定 + 10 条常见问题，一条一块，共 32 块（常见问题里有不少"长得像"的）。
  v1  只用 embedding，拿原话去找（17 篇的做法）
  v2  + 分块改进：书目从"《小王子》｜圣埃克苏佩里｜童话｜……"这种竖线格式，改写成完整的句子
  v3  + 查询改写：DeepSeek 把问题改写成资料里的说法；一句话问了几件事，就拆成子问题分别找
  v4  + 混合检索：每个问题再加一路手写的 BM25（按字面找），两份名单用 RRF 按名次合并
  v5  + 重排：取前 8 块，交给 bge-reranker-v2-m3 和问题一起细读，重新排序

运行（项目根目录，先 export DEEPSEEK_API_KEY=你的key）：
  python code/18-rag-advanced/rag_upgrade.py
安装：pip install numpy sentence-transformers
"""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from sentence_transformers import CrossEncoder, SentenceTransformer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "common"))
from deepseek import chat  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data"
books = json.loads((DATA / "books.json").read_text(encoding="utf-8"))
docs = json.loads((DATA / "store_rules.json").read_text(encoding="utf-8")) + \
    json.loads((DATA / "store_faq.json").read_text(encoding="utf-8"))


def book_bar(b):        # 17 篇的写法：像表格里的一行
    return f"《{b['title']}》｜{b['author']}｜{b['category']}｜{b['price']:g} 元｜库存 {b['stock']} 本。{b['intro']}"


def book_sentence(b):   # 改进：带上"表头"，写成一句完整的话
    return f"《{b['title']}》是{b['author']}写的{b['category']}，{b['price']:g} 元，店里还有 {b['stock']} 本。{b['intro']}"


embedder = SentenceTransformer("BAAI/bge-small-zh-v1.5")
reranker = CrossEncoder("BAAI/bge-reranker-v2-m3")


class Index:
    """一个资料柜：每块的原文、向量、BM25 要用的分词结果。"""

    def __init__(self, book_text):
        self.chunks = [(b["id"], book_text(b)) for b in books] + [(d["id"], d["text"]) for d in docs]
        self.ids = [cid for cid, _ in self.chunks]
        self.text_of = dict(self.chunks)
        self.vectors = embedder.encode([t for _, t in self.chunks], normalize_embeddings=True)
        self.tokens = [tokenize(t) for _, t in self.chunks]
        self.avg_len = sum(map(len, self.tokens)) / len(self.tokens)
        self.df = Counter(w for toks in self.tokens for w in set(toks))   # 每个词出现在几块里


# ---------- 按意思找：embedding ----------
def embed_rank(ix, q):
    scores = ix.vectors @ embedder.encode(q, normalize_embeddings=True)
    return [ix.ids[i] for i in np.argsort(-scores)]


# ---------- 按字面找：手写 BM25 ----------
def tokenize(text):
    """简化的中文分词：字母数字整体保留，汉字按相邻两个字一组（"营业时间" → 营业、业时、时间）。
    实际项目一般用 jieba 这类分词库。"""
    words = re.findall(r"[A-Za-z0-9]+", text)
    for run in re.findall(r"[\u4e00-\u9fff]+", text):
        words += [run[i:i + 2] for i in range(len(run) - 1)] or [run]
    return words


def bm25_rank(ix, q, k1=1.5, b=0.75):
    scores = []
    for toks in ix.tokens:
        tf, s = Counter(toks), 0.0
        for w in set(tokenize(q)):
            if w not in tf:
                continue
            idf = math.log(1 + (len(ix.chunks) - ix.df[w] + 0.5) / (ix.df[w] + 0.5))   # 越少见的词越值钱
            # 出现得越多分越高，但有上限；长块打点折扣
            s += idf * tf[w] * (k1 + 1) / (tf[w] + k1 * (1 - b + b * len(toks) / ix.avg_len))
        scores.append(s)
    # 一个词都没对上的块（0 分）不进名单，不然它们也会按名次在 RRF 里白拿分
    return [ix.ids[i] for i in np.argsort(-np.array(scores), kind="stable") if scores[i] > 0]


# ---------- 几份名单合成一份：RRF，只看名次 ----------
def rrf(lists, k=60):
    score = Counter()
    for lst in lists:
        for rank, cid in enumerate(lst, 1):
            score[cid] += 1 / (k + rank)
    return [cid for cid, _ in score.most_common()]


def rerank(ix, q, cands):
    """重排：问题和每一块拼在一起读，直接打分。"""
    scores = reranker.predict([(q, ix.text_of[c]) for c in cands])
    return [c for _, c in sorted(zip(scores, cands), key=lambda x: -x[0])]


def round_robin(lists):
    """几个子问题各有一份名单：轮流各取一块，保证每个子问题都有份。"""
    out = []
    for group in zip(*lists):
        out += [c for c in group if c not in out]
    return out


# ---------- 查询改写：让 DeepSeek 用结构化输出交结果 ----------
REWRITE = """你是书店客服系统里的检索助手。把顾客最新的问题改写成适合在书店资料里检索的说法。
- 结合对话记录，把省略的部分补全
- 尽量用书店资料里常见的说法，比如营业时间、预订、退换、配送
- 如果一句话问了几件不同的事，拆成几个子问题；只问了一件事，子问题留空
只输出 JSON：{"改写": "改写后的问题", "子问题": ["子问题1", "子问题2"]}
例：顾客问"晚上八点过去还能买到《沙丘》吗？"，这句话问了两件事：那时候还营业吗、《沙丘》有没有货，输出
{"改写": "晚上八点还营业吗？《沙丘》有货吗？", "子问题": ["晚上八点还营业吗", "《沙丘》有没有货"]}"""
# 改写结果存进 rewrites.json：同一句话温度 0 也可能改得略有不同，存下来以后每次运行结果都一样。
# 想让 DeepSeek 重新改写，删掉这个文件再运行（数字可能会差一两道题）。
CACHE = Path(__file__).resolve().parent / "rewrites.json"
_cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}


def rewrite(question, history):
    convo = "".join(f"{'顾客' if r == 'user' else '店员'}：{c}\n" for r, c in history)
    key = convo + question
    if key not in _cache:
        out, _ = chat([{"role": "system", "content": REWRITE},
                       {"role": "user", "content": f"对话记录：\n{convo or '（无）'}\n顾客最新的问题：{question}"}],
                      json_mode=True)
        _cache[key] = json.loads(out)
        CACHE.write_text(json.dumps(_cache, ensure_ascii=False, indent=1), encoding="utf-8")
    return _cache[key]


OLD, NEW = Index(book_bar), Index(book_sentence)


def search(question, history, version):
    ix = OLD if version == 1 else NEW
    if version <= 2:
        return embed_rank(ix, question)

    def one(q):   # 一个查询在这个版本下的名单
        return embed_rank(ix, q) if version == 3 else rrf([embed_rank(ix, q), bm25_rank(ix, q)])

    rw = rewrite(question, history)
    if rw.get("子问题"):
        lists = [one(sq) for sq in rw["子问题"]]
        if version == 5:
            lists = [rerank(ix, sq, lst[:8]) for sq, lst in zip(rw["子问题"], lists)]
        return round_robin(lists)
    # 原话和改写是同一个问题的两种问法：各找一遍，合成一份名单；改歪了也有原话兜底
    merged = rrf([one(question), one(rw["改写"])])
    # 重排拿顾客的原话去读：改写只是为了查得到，意思以原话为准（多轮对话才用改写，原话里缺了上文）
    return rerank(ix, rw["改写"] if history else question, merged[:8]) if version == 5 else merged


# ---------- 测试题：问题 + 答案在哪几块 ----------
HOURS = [("user", "你们几点关门？"), ("assistant", "周二到周日晚上 9 点关门，周一店休。")]
TESTS = [("你们几点关门？", [], ["R01"]),
         ("那周日呢？", HOURS, ["R01"]),
         ("周一下午去店里，能买到《三体》吗？", [], ["R01", "B01"]),
         ("有东野圭吾的书吗？", [], ["B09", "B10"]),
         ("《人类简史》多少钱？", [], ["B11"]),
         ("霍金那本书还有货吗？", [], ["B07"]),
         ("书缺页了能换吗？", [], ["R05"]),
         ("没拆封的书能退钱吗？", [], ["F06"]),
         ("《流浪地球》没货了，能帮我订一本吗？", [], ["R02", "B03"]),
         ("我们公司想买 30 本书当年会礼物，有优惠吗？", [], ["F05"]),
         ("积分怎么算？", [], ["R04"]),
         ("怎么办会员？", [], ["F07"]),
         ("寄到外地要几天？", [], ["F09"]),
         ("寄到外地运费多少？", [], ["R06"]),
         ("能开发票吗？", [], ["F04"]),
         ("店门口能停车吗？", [], ["F03"]),
         ("二楼咖啡角几点开门？", [], ["F02"]),
         ("聊《三体》的那个沙龙什么时候办？", [], ["F08"]),
         ("家里的旧书能卖给你们吗？", [], ["R08"]),
         ("你们卖二手书吗？", [], ["F10"]),
         ("这周有什么优惠活动？", [], ["F01"]),
         ("想送朋友一本书，能帮忙包一下吗？", [], ["R10"]),
         ("读书会怎么报名？", [], ["R09"]),
         ("有适合十岁小孩看的童话吗？", [], ["B06"])]

print(f"资料柜：{len(NEW.chunks)} 块；测试题：{len(TESTS)} 道\n")
print("几道题的改写结果：")
for q, h, _ in [TESTS[1], TESTS[2], TESTS[9]]:
    print(f"  {q} → {json.dumps(rewrite(q, h), ensure_ascii=False)}")

NAMES = {1: "v1 只用 embedding", 2: "v2 + 书目写成句子", 3: "v3 + 查询改写", 4: "v4 + 混合检索", 5: "v5 + 重排"}
results = {"tests": [{"q": q, "gold": gold} for q, _, gold in TESTS], "top3": {}}   # 存给画图脚本用
for v in [1, 2, 3, 4, 5]:
    all_in, top1, misses = 0, 0, []
    results["top3"][v] = []
    for q, h, gold in TESTS:
        top = search(q, h, v)[:3]
        results["top3"][v].append(top)
        ok = all(g in top for g in gold)          # 答案需要的块，都进了前 3 名
        all_in += ok
        top1 += top[0] in gold                    # 排第一的就是需要的块
        if not ok or top[0] not in gold:
            misses.append(f"{q}  应为 {'+'.join(gold)}，前 3 名 {top}")
    print(f"\n{NAMES[v]}：全部找到@3 {all_in}/{len(TESTS)}，第一名命中 {top1}/{len(TESTS)}")
    for m in misses:
        print(f"    {m}")

(Path(__file__).resolve().parent / "results.json").write_text(
    json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")

# ---------- 混合检索拆开看：两份名单、各自的名次、RRF 合并后的得分 ----------
q = "你们卖二手书吗？"
e, bm = embed_rank(NEW, q), bm25_rank(NEW, q)
print(f"\n【混合检索】{q}")
print(f"  BM25 名单里只有 {len(bm)} 块（至少对上一个词的）")
for cid in rrf([e, bm])[:3]:
    re_ = e.index(cid) + 1
    if cid in bm:
        rb = bm.index(cid) + 1
        part, total = f"BM25 第 {rb} 名，RRF = 1/{60 + re_} + 1/{60 + rb}", 1 / (60 + re_) + 1 / (60 + rb)
    else:
        part, total = f"BM25 没对上，RRF = 1/{60 + re_}", 1 / (60 + re_)
    print(f"  {cid}  embedding 第 {re_} 名，{part} = {total:.4f}  {NEW.text_of[cid][:16]}……")

# ---------- 回到 17 篇答错的那题：v5 找到的资料交给 DeepSeek ----------
q = "周一下午去店里，能买到《三体》吗？"
top = search(q, [], 5)[:3]
context = "\n".join(f"[{n}] {NEW.text_of[c]}" for n, c in enumerate(top, 1))
answer, _ = chat([{"role": "system", "content": "你是「街角书店」的线上店员。请只根据下面<资料>里的内容回答顾客的问题，"
                   "资料里没有的就说不清楚，回答简短，最后注明用到了哪几条资料。\n\n<资料>\n" + context + "\n</资料>"},
                  {"role": "user", "content": q}])
print(f"\n【顾客】{q}\n  v5 找到：{top}\n  回答：{answer}")
