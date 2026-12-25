"""调用 DeepSeek 的最小封装，全专题共用。

只用 Python 标准库，不用装任何包。API key 从环境变量读，不写进代码：
  export DEEPSEEK_API_KEY=你的key
"""
import json
import os
import sys
import urllib.request

API_URL = "https://api.deepseek.com/chat/completions"
# beta 地址多支持"前缀续写"：在 messages 末尾放一条带 prefix: True 的助手消息，模型接着它往下写
BETA_URL = "https://api.deepseek.com/beta/chat/completions"
MODEL = "deepseek-chat"


def post(body, beta=False):
    """把请求体原样发给 DeepSeek，返回解析后的完整 JSON。chat() 之外需要特殊参数时直接用它。"""
    key = os.environ.get("DEEPSEEK_API_KEY")
    if not key:
        sys.exit("请先在终端里运行：export DEEPSEEK_API_KEY=你的key")
    req = urllib.request.Request(BETA_URL if beta else API_URL, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read())


def chat(messages, json_mode=False, temperature=0):
    """发一次请求，返回 (回答文字, 这次请求的前文 token 数)。

    temperature 默认 0：每次尽量挑可能性最高的字，让读者自己跑出来的结果和文章里接近。
    前文 token 数取自 API 返回的 usage.prompt_tokens，是服务端真实计费的数，不是估算。
    """
    body = {"model": MODEL, "temperature": temperature, "messages": messages}
    if json_mode:
        body["response_format"] = {"type": "json_object"}   # 让服务端保证输出是合法 JSON
    data = post(body)
    return data["choices"][0]["message"]["content"].strip(), data["usage"]["prompt_tokens"]
