"""03｜Embedding 配套代码（选读）

做三件事，对应文章里的三段输出：
  1. 手工打分的二维向量：亲手验证余弦相似度
  2. 真实 embedding 模型：猫、狗、老虎、汽车、自行车谁和谁像
  3. 街角书店：顾客问"有没有讲外星人的小说？"，关键词搜索 vs embedding 搜索

安装：uv pip install numpy sentence-transformers
运行：python code/03-embedding/embedding_demo.py
第一次运行会下载约 95MB 的模型；国内下载慢，可以先执行 export HF_ENDPOINT=https://hf-mirror.com
"""
import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

# 书目是全专题共用的，放在 code/data/ 下，后面讲 RAG、工具、Agent 时还会用到
BOOKS_FILE = Path(__file__).resolve().parent.parent / "data" / "books.json"


def cosine(a, b):
    """余弦相似度：对应位置相乘再相加（点积），再除以两个向量长度的乘积。"""
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


# ===== 1. 手工打分的向量：[是不是动物, 体型大小] =====
# 数字是人随手定的，只为了能在纸上算一遍；真实模型的向量是训练出来的

hand = {
    "猫": np.array([1, 0.2]),
    "狗": np.array([1, 0.4]),
    "老虎": np.array([1, 0.8]),
    "自行车": np.array([0, 0.3]),
}
print("=== 1. 手工向量：和「猫」的余弦相似度 ===")
for word in ["狗", "老虎", "自行车"]:
    print(f"{word:<4}{cosine(hand['猫'], hand[word]):.2f}")


# ===== 2. 真实的 embedding 模型 =====
# bge-small-zh-v1.5：北京智源开源的中文 embedding 模型，把一段文字变成 512 个数

model = SentenceTransformer("BAAI/bge-small-zh-v1.5")

words = ["猫", "狗", "老虎", "汽车", "自行车"]
vecs = dict(zip(words, model.encode(words)))

print(f"\n=== 2. 真实模型：「猫」的向量有 {len(vecs['猫'])} 个数，前 6 个是 ===")
print(np.round(vecs["猫"][:6], 3))

print("\n=== 2. 真实模型：和「猫」的余弦相似度 ===")
for word in words[1:]:
    print(f"{word:<4}{cosine(vecs['猫'], vecs[word]):.3f}")


# ===== 3. 街角书店：关键词搜索 vs embedding 搜索 =====

books = json.loads(BOOKS_FILE.read_text(encoding="utf-8"))
question = "有没有讲外星人的小说？"
keyword = "外星人"

# 关键词搜索：书名或简介里必须真的出现这三个字
hits = [b["title"] for b in books if keyword in b["title"] + b["intro"]]
print(f"\n=== 3. 关键词搜索「{keyword}」：找到 {len(hits)} 本 ===")
for title in hits:
    print(f"  《{title}》")

# embedding 搜索：把问题和每本书的"书名 + 简介"都变成向量，按余弦相似度排序。
# 不管字面上有没有相同的字，只看意思像不像
texts = [f"《{b['title']}》{b['intro']}" for b in books]
book_vecs = model.encode(texts)
q_vec = model.encode(question)

ranked = sorted(zip(books, book_vecs), key=lambda x: -cosine(q_vec, x[1]))
print(f"\n=== 3. embedding 搜索「{question}」：全部 12 本的排名 ===")
for i, (book, vec) in enumerate(ranked, 1):
    print(f"{i:>2}. {cosine(q_vec, vec):.3f}  《{book['title']}》（{book['category']}）")
