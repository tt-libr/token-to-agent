"""19 篇动手（一）：不用 API，手写一次工具调用往返，看清模型到底看到了什么、写出了什么。

用本地的 Qwen2.5-1.5B-Instruct（16 篇用过）：
  ① 按对话模板把工具清单和顾客的问题拼成前文，打印出来
  ② 模型往下写，写出来的只是一段带 <tool_call> 标签的文字
  ③ 程序从文字里找出申请单，真正去执行
  ④ 把执行结果拼回前文，再让模型往下写，得到回答

运行（项目根目录）：python code/19-function-calling/raw_template.py
安装：pip install torch transformers
"""
import json
import re
import sys
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bookstore_tools import TOOLS, run_tool  # noqa: E402

NAME = "Qwen/Qwen2.5-1.5B-Instruct"
DEVICE = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
tok = AutoTokenizer.from_pretrained(NAME)
model = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32).to(DEVICE).eval()

SYSTEM = "你是「街角书店」的线上店员。"


def prompt_text(messages):
    """按对话模板，把系统提示词、工具清单、对话拼成模型真正看到的一整段文字。"""
    return tok.apply_chat_template(messages, tools=TOOLS, tokenize=False, add_generation_prompt=True)


@torch.no_grad()
def generate(text):
    """每次挑可能性最大的 token（温度 0），写到〔结束〕为止。"""
    ids = tok(text, return_tensors="pt").input_ids.to(DEVICE)
    out = model.generate(ids, max_new_tokens=120, do_sample=False, repetition_penalty=1.0)
    return tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True).strip()


question = "《三体》现在还剩几本？"
messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
first = prompt_text(messages)
print("【① 模型真正看到的前文】")
print(first)

written = generate(first)
print("【② 模型写出来的】")
print(written)

# ③ API 服务器做的事：从文字里找出 <tool_call> 标签，取出里面的 JSON
calls = [json.loads(m) for m in re.findall(r"<tool_call>\s*(.*?)\s*</tool_call>", written, re.S)]
messages.append({"role": "assistant", "content": "", "tool_calls": [{"type": "function", "function": c} for c in calls]})
print("\n【③ 程序执行】")
for c in calls:
    result = run_tool(c["name"], c["arguments"])
    print(f"{c['name']}({json.dumps(c['arguments'], ensure_ascii=False)}) → {json.dumps(result, ensure_ascii=False)}")
    messages.append({"role": "tool", "content": json.dumps(result, ensure_ascii=False)})

second = prompt_text(messages)
print("\n【④ 第二次请求，前文里新增的部分】")
print(second[len(first):])
print("【⑤ 模型看着结果写的回答】")
print(generate(second))
