"""02｜分词与 BPE 配套代码（选读）：三个真实模型的分词器，切同几句话

GPT-4o、DeepSeek-V3、Qwen2.5 各有自己的一本词表。只下载分词器文件，不用下载模型本身。

安装：uv pip install tiktoken tokenizers huggingface_hub
运行：python code/02-bpe/real_tokenizers.py
第一次运行会下载几个分词器文件（各几 MB）；国内下载慢，可以先执行 export HF_ENDPOINT=https://hf-mirror.com
"""
import tiktoken
from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer

# GPT-4o 的分词器随 tiktoken 一起发布；另外两家从开源的模型仓库里只下载 tokenizer.json 这一个文件
gpt = tiktoken.get_encoding("o200k_base")
deepseek = Tokenizer.from_file(hf_hub_download("deepseek-ai/DeepSeek-V3", "tokenizer.json"))
qwen = Tokenizer.from_file(hf_hub_download("Qwen/Qwen2.5-0.5B-Instruct", "tokenizer.json"))


def encode_gpt(text):
    ids = gpt.encode(text)
    return ids, [gpt.decode([i]) for i in ids]                   # 每个编号单独换回文字


def hf_encoder(tok):
    def encode(text):
        ids = tok.encode(text, add_special_tokens=False).ids
        return ids, [tok.decode([i]) for i in ids]
    return encode


TOKENIZERS = [("GPT-4o", encode_gpt), ("DeepSeek-V3", hf_encoder(deepseek)), ("Qwen2.5", hf_encoder(qwen))]


def show(pieces):
    # 空格显示成 ␣；单独解码不出来的"半个字"（字节碎片）会显示成 �
    return "".join(f"[{p.replace(' ', '␣')}]" for p in pieces)


print(f"词表大小：GPT-4o {gpt.n_vocab}，DeepSeek-V3 {deepseek.get_vocab_size()}，Qwen2.5 {qwen.get_vocab_size()}")

for text in ["有没有像《三体》这样的科幻小说？", "science fiction", "unreadable", "饕餮", "😀"]:
    print(f"\n=== {text} ===")
    for name, encode in TOKENIZERS:
        ids, pieces = encode(text)
        print(f"{name:<12}{len(ids):>2} 个 token  {show(pieces)}")

# 同一个 token，在不同模型里的编号也不一样：每家都有自己的一套"条形码"
print("\n=== 「科幻」这一块在三家词表里的编号 ===")
for name, encode in TOKENIZERS:
    ids, pieces = encode("科幻")
    print(f"{name:<12}{show(pieces)}  编号 {ids}")

# 生僻字切成了字节碎片，编号很小：它们很可能就是起点词表里那 256 种单个字节
print("\n=== 「饕餮」的编号 ===")
for name, encode in TOKENIZERS:
    print(f"{name:<12}{encode('饕餮')[0]}")
