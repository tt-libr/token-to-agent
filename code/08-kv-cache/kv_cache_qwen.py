"""08｜KV 缓存 配套代码（选读）：在真实的 Qwen2.5-0.5B 上看 KV 缓存

  1. 缓存长什么样：读完顾客的问题后，缓存里存了什么形状的 K、V；再写 1 个 token，多了什么
  2. 开不开缓存：写同样长的回答，各用多久，写出来的一样吗
  3. Prefill 和 Decode：一段 1000 多个 token 的输入，一次性读完 vs 一个一个读，各用多久
  4. 不同模型，每个 token 的缓存有多大

安装：uv pip install torch transformers
运行：python code/08-kv-cache/kv_cache_qwen.py
（用 CPU 跑，第 2 部分不开缓存那几次比较慢，全部跑完约 4 分钟；用时和你的电脑有关，看倍数就好）
"""
import sys
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.bookstore import load_books  # noqa: E402

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).eval()
cfg = model.config
torch.manual_seed(0)


# ===== 1. 缓存长什么样 =====
print("=== 1. 缓存长什么样 ===")
QUESTION = "有没有像《三体》这样的科幻小说？"
ids = tokenizer(QUESTION, return_tensors="pt").input_ids
with torch.no_grad():
    out = model(ids, use_cache=True)                        # Prefill：一次读完整个问题
    cache = out.past_key_values
    k = cache.layers[0].keys
    print(f"读完问题（{ids.shape[1]} 个 token）后，第 1 层的 K 形状 {list(k.shape)}")
    nxt = out.logits[:, -1].argmax(-1, keepdim=True)
    out = model(nxt, past_key_values=cache, use_cache=True)  # Decode：只送新的 1 个 token
    k = out.past_key_values.layers[0].keys
    print(f"再写 1 个 token 后，第 1 层的 K 形状 {list(k.shape)}   ← 位置多了 1 个")
print(f"一共 {len(cache.layers)} 层，每层都有这样一份 K 和一份 V")

head_dim = cfg.hidden_size // cfg.num_attention_heads
per_token = 2 * cfg.num_hidden_layers * cfg.num_key_value_heads * head_dim
print(f"每个 token 存 2（K 和 V）× {cfg.num_hidden_layers} 层 × {cfg.num_key_value_heads} 份 × {head_dim} 个数"
      f" = {per_token:,} 个数")

# ===== 2. 开不开缓存 =====
print("\n=== 2. 开不开缓存：写同样长的回答 ===")
messages = [{"role": "user", "content": "用三百字左右，给顾客介绍一下《三体》这本书。"}]
prompt = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True)


def generate(n, use_cache):
    """每次挑可能性最高的 token（贪心），写满 n 个"""
    seq = prompt["input_ids"]
    start = time.time()
    with torch.no_grad():
        cache = None
        for step in range(n):
            if not use_cache:
                logits = model(seq, use_cache=False).logits               # 不开缓存：每一轮整段重算
            elif step == 0:
                out = model(seq, use_cache=True)                          # Prefill：读完整段输入
                logits, cache = out.logits, out.past_key_values
            else:
                out = model(seq[:, -1:], past_key_values=cache, use_cache=True)   # Decode：只送最新的 1 个
                logits, cache = out.logits, out.past_key_values
            seq = torch.cat([seq, logits[:, -1].argmax(-1, keepdim=True)], dim=1)
    return seq[0, prompt["input_ids"].shape[1]:], time.time() - start


generate(5, True)                                           # 先热身一次，免得第一次计时偏慢
print("写多少个 token   开缓存    不开缓存   慢了几倍   两次写出来的一样吗")
for n in (100, 200, 400):
    a, t_cache = generate(n, True)
    b, t_none = generate(n, False)
    same = "一样" if torch.equal(a, b) else "不一样"
    print(f"   {n:>3} 个      {t_cache:5.1f} 秒   {t_none:6.1f} 秒    {t_none / t_cache:4.1f} 倍     {same}")
print("开头是：" + tokenizer.decode(a[:40]).replace("\n", " ") + "……")

# ===== 3. Prefill 和 Decode =====
print("\n=== 3. Prefill 和 Decode ===")
books = load_books()
text = "店里的书：\n" + "\n".join(f"《{b['title']}》{b['author']}：{b['intro']}" for b in books)
long_ids = tokenizer(text * 2, return_tensors="pt").input_ids     # 书目重复两遍，凑成 1000 多个 token
n_tok = long_ids.shape[1]
with torch.no_grad():
    model(long_ids[:, :50])                                  # 热身
    start = time.time()
    out = model(long_ids, use_cache=True)                    # 一次性读完：同一层里所有位置一起算
    t_parallel = time.time() - start

    start = time.time()
    cache = None
    for i in range(n_tok):                                   # 故意一个一个读：每次只送 1 个 token
        o = model(long_ids[:, i:i + 1], past_key_values=cache, use_cache=True)
        cache = o.past_key_values
    t_serial = time.time() - start

    cache, nxt = out.past_key_values, out.logits[:, -1].argmax(-1, keepdim=True)
    start = time.time()
    for _ in range(20):                                      # Decode：接着写 20 个 token
        o = model(nxt, past_key_values=cache, use_cache=True)
        cache, nxt = o.past_key_values, o.logits[:, -1].argmax(-1, keepdim=True)
    t_decode = (time.time() - start) / 20

print(f"输入 {n_tok} 个 token")
print(f"一次性读完（Prefill）：{t_parallel:.2f} 秒")
print(f"一个一个读：          {t_serial:.2f} 秒（慢了 {t_serial / t_parallel:.0f} 倍）")
print(f"之后每写 1 个 token（Decode）：{t_decode:.3f} 秒")

# ===== 4. 不同模型，每个 token 的缓存有多大 =====
# 配置来自各模型在 Hugging Face 上的 config.json；每个数按 2 个字节算（bf16/fp16，推理时最常用）
print("\n=== 4. 每个 token 的 KV 缓存有多大（每个数 2 个字节）===")
models = [
    ("Llama 2 7B（不共用 K、V）", 2 * 32 * 32 * 128),          # 32 层 × 32 份 × 128 个数
    ("Qwen2.5-7B（GQA）", 2 * 28 * 4 * 128),                    # 28 层 × 4 份 × 128 个数
    ("Qwen2.5-0.5B（GQA）", per_token),                          # 24 层 × 2 份 × 64 个数
    ("DeepSeek-V3（MLA）", 61 * (512 + 64)),                    # 61 层，每层只存一个压缩后的 576 个数
]
for name, n in models:
    kb = n * 2 / 1024
    print(f"{name:<22} 每个 token {n:>9,} 个数 = {kb:6.0f} KB   3.2 万个 token = {kb * 32768 / 1024 / 1024:5.1f} GB")
mha = 61 * 128 * (192 + 128)                                    # 如果 128 个头各存一份完整的 K（192 个数）和 V（128 个数）
print(f"DeepSeek-V3 要是不压缩，每个 token 要存 {mha:,} 个数，是压缩后的 {mha / (61 * 576):.0f} 倍")
