"""05｜注意力 配套代码（选读）：用小数字手写一遍注意力

例句"店员推荐了《三体》，顾客翻了翻，又把它放回了书架。"里挑三个词：店员 → 三体 → 它。
每个词的向量只有 2 个数：[像东西的程度, 像人的程度]。三张参数表是示意的，假设已经训练好。

安装：uv pip install numpy
运行：python code/05-attention/attention.py
"""
import numpy as np

words = ["店员", "三体", "它"]                   # 按句子里的顺序
X = np.array([[0, 1],                            # 店员：像人
              [1, 0],                            # 三体：像东西
              [0.5, 0.5]])                       # 它：说不清

W_Q = np.array([[1, 0], [1, 0]])                 # 三张参数表
W_K = np.array([[2, 0], [0, 2]])
W_V = np.array([[1, 0], [0, 1]])


def fmt(v):
    return "[" + ", ".join(f"{x:g}" if x == int(x) else f"{x:.2f}" for x in v) + "]"


def softmax(scores):
    e = np.exp(scores)                           # 取 e 的次方，全部变成正数；负无穷会变成 0
    return e / e.sum(axis=1, keepdims=True)      # 每一行按比例分成百分比


def attention(X, W_Q, W_K, W_V):
    Q, K, V = X @ W_Q, X @ W_K, X @ W_V          # 词的向量 × 参数表，得到 Q、K、V
    scores = Q @ K.T                             # 每个词的 Q 和每个词的 K 做点积（真实模型还会再除以一个数，见"深入一点"）
    later = np.triu(np.ones_like(scores), k=1) == 1
    scores = np.where(later, -np.inf, scores)    # 因果遮罩：后面的词分数改成负无穷
    weights = softmax(scores)                    # 换成百分比
    return Q, K, V, scores, weights, weights @ V # 按百分比混合 V


def show(title, rows, cell):
    print(title)
    for i, w in enumerate(words):
        print(f"{w} 看：" + "   ".join(f"{words[j]} {cell(rows[i][j])}" for j in range(len(words))))


Q, K, V, scores, weights, out = attention(X, W_Q, W_K, W_V)

print("=== 第 1 步：Q、K、V = 词的向量 × 参数表 ===")
for i, w in enumerate(words):
    print(f"{w}  Q = {fmt(Q[i])}  K = {fmt(K[i])}  V = {fmt(V[i])}")

show("\n=== 第 2 步：打分，Q 和每个词的 K 做点积（遮住 = 后面的词，看不到）===",
     scores, lambda s: "遮住" if np.isinf(s) else f"{s:g}")
show("\n=== 第 3 步：softmax，把分数换成百分比 ===", weights, lambda p: f"{p:.0%}")

print("\n=== 第 4 步：按百分比混合 V，得到新向量 ===")
for i, w in enumerate(words):
    parts = " + ".join(f"{weights[i][j]:.0%}×{fmt(V[j])}" for j in range(len(words)) if weights[i][j] > 0)
    print(f"{w}  {parts}  =  {fmt(out[i])}")

print("\n=== 对比：Q 参数表换成两行都是 [0, 1]，每个词都去找「像人的」===")
_, _, _, _, weights, out = attention(X, np.array([[0, 1], [0, 1]]), W_K, W_V)
i = words.index("它")
print("它 看：" + "   ".join(f"{words[j]} {weights[i][j]:.0%}" for j in range(len(words))) + f"    新向量 {fmt(out[i])}")
