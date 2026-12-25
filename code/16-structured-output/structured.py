"""16 篇动手：同样 8 条顾客留言，让 Qwen2.5-1.5B-Instruct 提取成 JSON，比较三种做法：
  ① 只靠 prompt        ② prompt + 校验 + 带着错误信息重试（最多 2 次）        ③ 约束解码

运行（项目根目录）：
  python code/16-structured-output/structured.py

要装 pydantic（pip install pydantic）。第一次要把 15 万个 token 的文字准备好，多等几秒。
有 GPU 就用 GPU（Mac 的 MPS 或 NVIDIA 的 CUDA），比 CPU 快好几倍；没有也能跑，只是慢一些。
"""
import json
import re
import warnings
from collections import Counter
from typing import Literal

import torch
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from transformers import AutoModelForCausalLM, AutoTokenizer

warnings.filterwarnings("ignore")

# ---------- 格式只定义一次：Pydantic 类 ----------
INTENTS = ["找书", "预订", "投诉", "其他"]


class Extract(BaseModel):
    model_config = ConfigDict(extra="forbid")          # 不许多出别的字段
    意图: Literal["找书", "预订", "投诉", "其他"] = Field(description="顾客想办的事；都不像就选其他")
    书名: str = Field(pattern=r"^[^《》]*$", description="提到的书名，不带书名号，没有就写空字符串")
    数量: int = Field(ge=0, description="要几本，没提到就写 0")


# ---------- 模型 ----------
NAME = "Qwen/Qwen2.5-1.5B-Instruct"
tok = AutoTokenizer.from_pretrained(NAME)
DEVICE = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
model = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32).to(DEVICE)
model.eval()
end_id = tok.convert_tokens_to_ids("<|im_end|>")
vocab = [tok.decode([i]) for i in range(len(tok))]   # 每个 token 对应的文字，提前准备好

PROMPT = ('从顾客的留言里提取信息，只输出一个 JSON，不要任何其他文字。格式：\n'
          '{"意图": "找书" 或 "预订" 或 "投诉" 或 "其他", "书名": "提到的书名，不带书名号，没有就写空字符串", '
          '"数量": 要几本（整数），没提到就写 0}\n\n留言：')


def chat_ids(turns):
    """turns：[(角色, 内容), ...]，按对话模板拼好，返回 token 序列。"""
    msgs = [{"role": r, "content": c} for r, c in turns]
    return tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True)["input_ids"].to(DEVICE)


def pick(logits, temperature):
    """温度 0：挑分数最高的；否则按可能性抽签。"""
    if temperature == 0:
        return logits.argmax().item()
    return torch.multinomial(torch.softmax(logits / temperature, dim=-1), 1).item()


# ---------- 检查员：再往后写，还有没有可能写成合格的 JSON ----------
HEAD, MID1, MID2, TAIL = '{"意图": "', '", "书名": "', '", "数量": ', "}"


def ok_prefix(s):
    """s 是不是"还在路线图上"。"""
    if len(s) <= len(HEAD):
        return HEAD.startswith(s)                              # 还在写开头那段固定的文字
    if not s.startswith(HEAD):
        return False
    rest = s[len(HEAD):]
    for opt in INTENTS:
        if opt.startswith(rest):                               # 正在写意图，还没写完
            return True
        if rest.startswith(opt):
            r = rest[len(opt):]
            if len(r) <= len(MID1):
                return MID1.startswith(r)
            if not r.startswith(MID1):
                return False
            r = r[len(MID1):]
            title = re.match(r'[^"\\\n《》]{0,30}', r).group()  # 书名：除了引号、书名号、换行，什么字都行
            r = r[len(title):]
            if len(r) <= len(MID2):
                return MID2.startswith(r)
            if not r.startswith(MID2):
                return False
            r = r[len(MID2):]
            num = re.match(r"[0-9]{0,3}", r).group()            # 数量：最多 3 位数字
            r = r[len(num):]
            return r == "" or (num != "" and r == TAIL)         # 写完数字，只能接右括号
    return False


def done(s):
    return re.fullmatch(r'\{"意图": "(找书|预订|投诉|其他)", "书名": "[^"\\\n《》]*", "数量": [0-9]+\}', s) is not None


@torch.no_grad()
def generate(ids, temperature=0.0, constrained=False, max_new=60, show=False):
    """一个 token 一个 token 地写。constrained=True 时，每一步先划掉走不通的 token。"""
    out, s, past = [], "", None
    cur = ids
    for _ in range(max_new):
        res = model(cur, past_key_values=past, use_cache=True)
        past, logits = res.past_key_values, res.logits[0, -1]
        if constrained:
            order = logits.argsort(descending=True).tolist()   # 从分数最高的往下看
            if temperature == 0:
                nxt = next(i for i in order if vocab[i] and ok_prefix(s + vocab[i]))
            else:
                # 只在前 1000 名里找（后面的可能性小到可以忽略），不允许的分数改成负无穷，再抽签
                allowed = [i for i in order[:1000] if vocab[i] and ok_prefix(s + vocab[i])]
                allowed = allowed or [i for i in order if vocab[i] and ok_prefix(s + vocab[i])]
                masked = torch.full_like(logits, float("-inf"))
                masked[allowed] = logits[allowed]
                nxt = pick(masked, temperature)
            if show and s == HEAD:                              # 写到意图的值时，把划掉的过程打印出来
                probs = torch.softmax(logits, dim=-1)
                kept = sum(probs[i].item() for i in order[:2000] if vocab[i] and ok_prefix(s + vocab[i]))
                print("  写「意图」的值时，可能性表的前 6 名：")
                for i in order[:6]:
                    p = probs[i].item()
                    mark = f"保留 → 放大成 {p / kept:.0%}" if vocab[i] and ok_prefix(s + vocab[i]) else "划掉"
                    print(f"    {vocab[i]!r:<8}{p:6.1%}   {mark}")
        else:
            nxt = pick(logits, temperature)
            if nxt == end_id:
                break
        out.append(nxt)
        s += vocab[nxt]
        cur = torch.tensor([[nxt]], device=DEVICE)
        if constrained and done(s):
            break
    return tok.decode(out).strip()


# ---------- 程序这边的验收 ----------
def explain(e):
    """把 Pydantic 的错误翻成一句中文，用来退回给模型重写。"""
    if isinstance(e, json.JSONDecodeError):
        return "你的输出不是合法的 JSON。"
    msgs = []
    for err in e.errors():
        field, typ, got = ".".join(map(str, err["loc"])), err["type"], err.get("input")
        if typ == "literal_error":
            msgs.append(f'"{field}"只能是"找书""预订""投诉""其他"之一，你写的是"{got}"。')
        elif typ == "string_pattern_mismatch":
            msgs.append(f'"{field}"不要带书名号，你写的是"{got}"。')
        elif typ == "missing":
            msgs.append(f'缺少字段"{field}"。')
        elif typ == "extra_forbidden":
            msgs.append(f'不能有字段"{field}"。')
        else:
            msgs.append(f'"{field}"的值不对：{got!r}。')
    return "".join(msgs)


def check(text):
    """能解析、字段齐、值合规，返回 (Extract 对象, None)；否则返回 (None, 错误说明)。"""
    try:
        return Extract.model_validate_json(text), None
    except ValidationError as e:
        if any(err["type"] == "json_invalid" for err in e.errors()):
            return None, "你的输出不是合法的 JSON。"
        return None, explain(e)


def clean(text):
    """最常见的两种错先自己修：去掉前后的 ```json 代码块；只取第一个 { 到最后一个 } 之间的内容。"""
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    i, j = text.find("{"), text.rfind("}")
    return text[i:j + 1] if 0 <= i < j else text


def with_retry(msg, temperature, tries=2):
    """先清理再校验；还不合格，就把具体的错误说明接在对话后面，让它重写，最多 tries 次。"""
    turns = [("user", PROMPT + msg)]
    out = clean(generate(chat_ids(turns), temperature))
    for _ in range(tries):
        ok, err = check(out)
        if ok:
            break
        if err.startswith("你的输出不是合法的 JSON"):
            err = "你的输出不是合法的 JSON，只输出 JSON 本身，不要用代码块包起来，也不要加别的文字。"
        turns += [("assistant", out), ("user", f"{err}请修正后重新输出。")]
        out = clean(generate(chat_ids(turns), temperature))
    return out


def kind(out, err):
    """把不合格的输出归个类，方便统计。"""
    if out.lstrip().startswith("```"):
        return "用代码块包起来"
    if err.startswith("你的输出不是合法的 JSON"):
        return "不是合法的 JSON"
    return "字段或值不合规"


MESSAGES = [("我要两本《三体》，周六下午来拿。", ("预订", "三体", 2)),
            ("你们这有没有《白夜行》？", ("找书", "白夜行", 0)),
            ("上次买的《活着》缺了好几页，怎么办？", ("投诉", "活着", 0)),
            ("你们几点关门？", ("其他", "", 0)),
            ("帮我留三本《小王子》，送给班上的同学。", ("预订", "小王子", 3)),
            ("有没有东野圭吾的推理小说？", ("找书", "", 0)),
            ("快递把《沙丘》的封面压坏了。", ("投诉", "沙丘", 0)),
            ("可以用支付宝付款吗？", ("其他", "", 0))]


def verdict(out, want):
    ok, err = check(out)
    if not ok:
        return False, False, err
    right = (ok.意图, ok.书名, ok.数量) == want
    return True, right, "格式合格，内容也对" if right else f"格式合格，内容不对（应该是 {want}）"


print("=== Pydantic 自动生成的 JSON Schema ===")
print(json.dumps(Extract.model_json_schema(), ensure_ascii=False, indent=2))

print("\n=== ① 温度 0，每条各跑一次 ===")
for n, (msg, want) in enumerate(MESSAGES, 1):
    ids = chat_ids([("user", PROMPT + msg)])
    print(f"【{n}】{msg}")
    for name, kw in [("只靠 prompt", {}), ("约束解码", {"constrained": True, "show": n == 4})]:
        out = generate(ids, **kw)
        print(f"  {name}：{out!r}  → {verdict(out, want)[2]}")

print("\n=== ② 温度 1，每条各跑 5 次，一共 40 次 ===")
torch.manual_seed(0)
methods = [("只靠 prompt", lambda m: generate(chat_ids([("user", PROMPT + m)]), 1.0)),
           ("加校验重试", lambda m: with_retry(m, 1.0)),
           ("约束解码", lambda m: generate(chat_ids([("user", PROMPT + m)]), 1.0, constrained=True))]
for name, fn in methods:
    passed, right, kinds, examples, wrong = 0, 0, Counter(), [], Counter()
    for msg, want in MESSAGES:
        for _ in range(5):
            out = fn(msg)
            ok, r, why = verdict(out, want)
            passed, right = passed + ok, right + r
            if ok and not r:
                wrong[out] += 1                                 # 格式合格、内容不对的，记下来
            if not ok:
                kinds[kind(out, why)] += 1
                if kind(out, why) == "字段或值不合规":
                    examples.append((out, why))
    print(f"{name}：格式合格 {passed}/40，内容也对 {right}/40")
    if kinds:
        print(f"    不合格的：{dict(kinds)}")
    for out, why in examples[:3]:
        print(f"    {out[:70]!r}\n      {why}")
    if name == "约束解码":
        print(f"    格式合格、内容不对的：{dict(wrong)}")
