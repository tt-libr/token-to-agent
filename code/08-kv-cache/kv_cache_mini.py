"""08｜KV 缓存 配套代码（选读）：自己给注意力加上 KV 缓存

一层注意力（单头，参数随机），逐个读入 6 个 token：
  不开缓存：每来一个新 token，把到目前为止的所有 token 整段重算一遍
  开缓存：  只给新 token 算 Q、K、V，K、V 接到缓存后面，用新 token 的 Q 去和缓存里所有的 K 打分
比较两种做法给新 token 算出的结果是不是一样，并看缓存怎么一格一格变长。

安装：uv pip install torch
运行：python code/08-kv-cache/kv_cache_mini.py
"""
import torch

torch.manual_seed(0)
D = 8                                            # 每个 token 8 个数
W_Q, W_K, W_V = (torch.randn(D, D) for _ in range(3))   # 三张参数表（权重矩阵）
x = torch.randn(6, D)                            # 6 个 token 的向量


def attention(q, k, v):
    """q 是新 token 的 Q；k、v 是它能看到的所有 token（自己和前面）的 K、V"""
    weights = torch.softmax(q @ k.T / D ** 0.5, dim=-1)   # 打分 → softmax
    return weights @ v                                    # 加权求和


cache_k = torch.empty(0, D)
cache_v = torch.empty(0, D)
print("第几个 token   缓存里 K 的形状   两种做法的结果差多少")
for t in range(6):
    # 不开缓存：前 t+1 个 token 的 Q、K、V 全部重算，取最后一个位置
    seen = x[: t + 1]
    full = attention(seen[-1:] @ W_Q, seen @ W_K, seen @ W_V)

    # 开缓存：只给新 token 算 Q、K、V，K、V 接到缓存后面
    new = x[t: t + 1]                                # 新来的 token
    q, k, v = new @ W_Q, new @ W_K, new @ W_V        # 只给它算 Q、K、V
    cache_k = torch.cat([cache_k, k])                # K、V 接到缓存后面
    cache_v = torch.cat([cache_v, v])
    cached = attention(q, cache_k, cache_v)          # 新 token 的 Q，和缓存里所有的 K 打分

    print(f"    {t + 1}           {list(cache_k.shape)}          {(full - cached).abs().max().item():.1e}")
