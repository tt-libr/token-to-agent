"""15 篇动手：prompt 和温度，改的都是那张可能性表。

运行（项目根目录）：
  python code/15-prompt/prob_table.py

用 Qwen2.5-1.5B-Instruct 打印写回答第一个 token 时的可能性表：
  1. 不给例子 vs 给 4 个例子，表怎么变
  2. 同一张表，温度不同，第一名还剩多少可能性、top-p 要留下几个 token
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
model.eval()


def first_token_logits(messages):
    """返回 (前文的 token 序列, 写回答第一个 token 时每个候选的打分)。"""
    ids = tok.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True)["input_ids"]
    with torch.no_grad():
        return ids, model(ids).logits[0, -1].float()


def top_text(p, k):
    top = torch.topk(p, k)
    return "  ".join(f"{tok.decode(int(i))!r} {v:.1%}" for v, i in zip(top.values, top.indices))


def generate(ids, **kw):
    # Qwen 默认的生成配置带了"重复惩罚"，会压低前文出现过的 token，
    # 这里关掉，让挑字只受温度影响，和打印出来的可能性表对得上
    out = model.generate(ids, max_new_tokens=60, repetition_penalty=1.0, **kw)
    return tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True).replace("\n", " ")


# ---------- 1. 给不给例子 ----------
print("=== 1. 给不给例子 ===")
TASK = "把顾客的留言分类，类别只有四种：找书、预订、投诉、其他。"
SHOTS = ("\n\n留言：有没有刘慈欣的书？\n类别：找书\n\n留言：《活着》帮我留两本，明天来拿。\n类别：预订"
         "\n\n留言：快递把书角压坏了。\n类别：投诉\n\n留言：可以用支付宝吗？\n类别：其他")
MSG = "上次买的书缺了好几页，怎么办？"
for name, prompt in [("不给例子", f"{TASK}\n\n留言：{MSG}"), ("给 4 个例子", f"{TASK}{SHOTS}\n\n留言：{MSG}\n类别：")]:
    ids, logits = first_token_logits([{"role": "user", "content": prompt}])
    print(f"【{name}】第一个 token：{top_text(torch.softmax(logits, -1), 3)}")
    print(f"  回答：{generate(ids, do_sample=False)}")

# ---------- 2. 温度 ----------
print("\n=== 2. 温度 ===")
ids, logits = first_token_logits([{"role": "system", "content": "你是街角书店的店员。"},
                                  {"role": "user", "content": "推荐一本科幻小说，一句话说理由。"}])
print(f"词表里一共 {logits.numel()} 个候选 token")
for T in [0.5, 1.0, 2.0]:
    # 温度：打分先除以 T 再换算成可能性。T<1 拉大差距，T>1 拉平差距
    p = torch.softmax(logits / T, dim=-1)
    rest = 1 - torch.topk(p, 3).values.sum().item()
    # top-p=0.9：从第一名往下加，加够 90% 为止，看要留下几个 token
    keep = int((torch.cumsum(torch.sort(p, descending=True).values, 0) < 0.9).sum()) + 1
    print(f"温度 {T}：{top_text(p, 3)}  其他 {rest:.1%}")
    print(f"        top-p=0.9 要留下 {keep} 个 token")

# 温度 0 就是每次挑第一名，问两次看是否一样；温度 2 抽一次，看尾巴上的 token 被抽中会怎样
# （温度 1 时回答每次都不一样，01 篇已经用 DeepSeek 演示过）
for k in range(2):
    print(f"温度 0 第 {k + 1} 次：{generate(ids, do_sample=False)[:50]}")
torch.manual_seed(0)
print(f"温度 2：{generate(ids, do_sample=True, temperature=2.0, top_k=0, top_p=1.0)[:50]}")
