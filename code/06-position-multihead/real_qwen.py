"""06｜位置编码与多头注意力 配套代码（选读）：在真实模型里看 RoPE 和多个头

用开源模型 Qwen2.5-0.5B-Instruct 和那句"有没有像《三体》这样的科幻小说？"：
  1. RoPE：取第 15 层第 14 个头里"这样的"的 Q 和"体"的 K，
     假装它们出现在不同位置，看打分怎么变：只要隔的位数一样，分数就一样
  2. 多头：336 个头各在看什么，挑三个有代表性的头，打印它们的注意力

安装：uv pip install torch transformers
运行：python code/06-position-multihead/real_qwen.py
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(MODEL)
# eager：用最直白的方式算注意力，才能取出每个头的百分比
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32, attn_implementation="eager").eval()
cfg = model.config
HEAD_DIM = cfg.hidden_size // cfg.num_attention_heads                 # 每个头分到的维数：896 ÷ 14 = 64

TEXT = "有没有像《三体》这样的科幻小说？"
ids = tokenizer(TEXT, return_tensors="pt").input_ids
tokens = [tokenizer.decode([t]) for t in ids[0]]
with torch.no_grad():
    out = model(ids, output_attentions=True, output_hidden_states=True)


def rotate_half(x):
    """RoPE 的旋转：把向量拆成前后两半，每一对数 (a, b) 一起转一个角度。"""
    a, b = x[..., : x.shape[-1] // 2], x[..., x.shape[-1] // 2:]
    return torch.cat([-b, a], dim=-1)


def rope(x, pos):
    """把一个头的 Q 或 K 按位置 pos 转一下。转多少度由公式定，不是训练出来的。"""
    cos, sin = model.model.rotary_emb(x[None, None], torch.tensor([[pos]]))
    return x * cos[0, 0] + rotate_half(x) * sin[0, 0]


# ===== 1. RoPE：打分只看隔了几位 =====
LAYER, HEAD = 14, 13                                                   # 从 0 开始数：第 15 层第 14 个头
attn = model.model.layers[LAYER].self_attn
h = model.model.layers[LAYER].input_layernorm(out.hidden_states[LAYER][0])   # 进这一层注意力之前的向量
kv_head = HEAD // (cfg.num_attention_heads // cfg.num_key_value_heads)      # Qwen 让每 7 个头共用一份 K、V 来省显存，这里照着取
qi, ki = tokens.index("这样的"), tokens.index("体")
q = attn.q_proj(h)[qi].view(cfg.num_attention_heads, HEAD_DIM)[HEAD]       # 还没转过的 Q
k = attn.k_proj(h)[ki].view(cfg.num_key_value_heads, HEAD_DIM)[kv_head]    # 还没转过的 K

print(f"=== 1. RoPE：第 {LAYER + 1} 层第 {HEAD + 1} 个头，「这样的」的 Q 和「体」的 K 放在不同位置时的打分 ===")
# 位置从 0 开始编号（句子里的第 1 个 token 是 0 号），打印时换成从 1 数
for q_pos, k_pos in [(6, 4), (106, 104), (1006, 1004), (12, 4), (30, 4), (1000, 4)]:
    with torch.no_grad():
        score = (rope(q, q_pos) @ rope(k, k_pos)).item() / HEAD_DIM ** 0.5   # 打分要除以 √64，见 05 篇"深入一点"
    print(f"「这样的」在第 {q_pos + 1:>4} 位，「体」在第 {k_pos + 1:>4} 位，隔 {q_pos - k_pos:>3} 位   打分 {score:.2f}")

# ===== 2. 多头：336 个头各在看什么 =====
A = torch.stack(out.attentions)[:, 0]                                  # [层, 头, 看的 token, 被看的 token]
T = len(tokens)
first = torch.stack([A[:, :, i, 0] for i in range(1, T)], dim=-1).mean(-1)      # 平均有多少给了第一个 token
prev = torch.stack([A[:, :, i, i - 1] for i in range(1, T)], dim=-1).mean(-1)   # 平均有多少给了前一个 token
n = cfg.num_hidden_layers * cfg.num_attention_heads
print(f"\n=== 2. 多头：{cfg.num_hidden_layers} 层 × {cfg.num_attention_heads} 个头 = {n} 个头 ===")
print(f"把一半以上注意力放在第一个 token「{tokens[0]}」上的头：{(first > 0.5).sum().item()} 个")
L, H = divmod(prev.argmax().item(), cfg.num_attention_heads)
print(f"最爱看「前一个 token」的头：第 {L + 1} 层第 {H + 1} 个，平均 {prev[L, H]:.0%}")

SHOW = [(L, H, "看前一个 token"), (14, 13, "「这样的」看书名"), (14, 3, "大多停在第一个 token")]
for layer, head, note in SHOW:
    print(f"\n第 {layer + 1} 层第 {head + 1} 个头（{note}）：每个 token 看前面各个 token 的百分比")
    for i, tok in enumerate(tokens):
        cells = [f"{A[layer, head, i, j].item():4.0%}" if j <= i else "   -" for j in range(T)]
        print(f"{tok:<4}" + " ".join(cells))
