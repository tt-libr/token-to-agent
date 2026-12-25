"""03｜Embedding 配套代码（选读）：亲眼看看大模型的 embedding 表

用一个真实的开源大模型 Qwen2.5-0.5B-Instruct，看三件事：
  1. 这张表有多大：多少行（词表大小）、每行多少个数（隐藏维度）
  2. 贯穿全专题的那句话，被换成了哪几个编号
  3. "查表"真的就是按编号取出那几行，没有任何计算

安装：uv pip install torch transformers
运行：python code/03-embedding/lookup_table.py
第一次运行会下载约 1GB 的模型；国内下载慢，可以先执行 export HF_ENDPOINT=https://hf-mirror.com
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
SENTENCE = "有没有像《三体》这样的科幻小说？"

tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)

# 模型里专门负责"编号 → 向量"的那一层，它的参数就是 embedding 表
embedding_layer = model.get_input_embeddings()
table = embedding_layer.weight                     # 形状：[词表大小, 隐藏维度]

rows, dims = table.shape
total = sum(p.numel() for p in model.parameters())
print("=== 1. embedding 表有多大 ===")
print(f"{rows} 行（每个 token 一行），每行 {dims} 个数")
print(f"一共 {table.numel() / 1e8:.2f} 亿个数，占整个模型 {total / 1e8:.2f} 亿个参数的 {table.numel() / total:.0%}")

# 分词：一句话 → 一串编号。逐个解码回文字，方便看清每个编号对应哪一块
ids = tokenizer.encode(SENTENCE)
print(f"\n=== 2. 「{SENTENCE}」被切成 {len(ids)} 个 token ===")
for i in ids:
    first3 = [round(x, 4) for x in table[i, :3].tolist()]       # 只看前 3 个数，保留 4 位小数，够看清"就是一串小数"
    print(f"{tokenizer.decode([i])!r:<8} 编号 {i:>6}   这一行的前 3 个数 {first3}")

# 两种取法对比：直接按下标取行 vs 让模型的 embedding 层自己算。
# 结果完全相同，说明 embedding 层做的事就是查表
by_index = table[ids]
by_layer = embedding_layer(torch.tensor(ids))
print("\n=== 3. 查表就是按编号取行 ===")
print(f"取出来的形状：{tuple(by_index.shape)}（{len(ids)} 个 token，每个 {dims} 个数）")
print(f"直接按下标取 和 embedding 层的输出 完全一样吗？ {torch.equal(by_index, by_layer)}")
