"""09｜SFT 与对话模板 配套代码（选读）：基座模型和指令模型，同一个问题怎么答

  Qwen2.5-1.5B（基座，只做过预训练）和 Qwen2.5-1.5B-Instruct（指令模型，又做了 SFT 等后训练），
  结构一模一样。同样三个问题，分别"直接把问题交给模型"和"先套上对话模板"，一共四种组合。

安装：uv pip install torch transformers
运行：python code/09-sft/base_vs_instruct.py
（第一次运行会下载两个模型，共约 6 GB；CPU 上跑完约 10 分钟，用时和你的电脑有关）
"""
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

QUESTIONS = [
    "有没有像《三体》这样的科幻小说？",
    "《三体》的作者是谁？",
    "推荐一本适合十岁孩子读的书。",
]
MAX_NEW = 200     # 每次最多写 200 个 token，写不完就截断
# 两个模型共用同一个词表，模板用指令模型自带的那套拼
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-1.5B-Instruct")
END_IDS = {tokenizer.convert_tokens_to_ids("<|im_end|>"), tokenizer.convert_tokens_to_ids("<|endoftext|>")}


def build(question, use_template):
    if not use_template:
        return question                                   # 原样交给模型，让它接着往下写
    # add_generation_prompt=True：在最后拼上 <|im_start|>assistant，留给模型续写
    return tokenizer.apply_chat_template([{"role": "user", "content": question}],
                                         tokenize=False, add_generation_prompt=True)


for name, label in [("Qwen/Qwen2.5-1.5B", "基座模型"), ("Qwen/Qwen2.5-1.5B-Instruct", "指令模型")]:
    model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32).eval()
    for use_template in [False, True]:
        print(f"===== {label} · {'套上模板' if use_template else '不套模板'} =====")
        for q in QUESTIONS:
            ids = tokenizer(build(q, use_template), return_tensors="pt").input_ids
            t0 = time.time()
            with torch.no_grad():
                out = model.generate(ids, max_new_tokens=MAX_NEW, do_sample=False)   # 每步挑可能性最高的
            new = out[0, ids.shape[1]:].tolist()
            stopped = new[-1] in END_IDS
            text = tokenizer.decode([t for t in new if t not in END_IDS])
            how = "自己写了结束符，停下" if stopped else f"写满 {MAX_NEW} 个 token 被截断"
            print(f"问：{q}")
            print(f"答：{text!r}")
            print(f"（{len(new)} 个 token，{time.time() - t0:.1f} 秒，{how}）\n")
    del model
