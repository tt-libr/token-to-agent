# 从 Token 到 Agent

一个系统讲大模型和 Agent 的中文专题：从"模型怎么一个字一个字写出回答"，一路讲到"怎么让 Agent 稳定地把一件事办完"。

- **大白话，但不丢学名**：不推公式，每个概念配一个能在纸上算一遍的小例子；第一次出现的术语都会点出学名，方便顺着查下去。
- **一个例子贯穿到底**：一家虚构的**街角书店**和它的 AI 助手。助手一站一站长大，从读懂顾客的一句话，到查库存、帮顾客留书，再到自己一步步办完一件事。
- **每篇都有图**：至少一张核心图，只看这张图就能把这篇的机制讲出来。
- **代码是选读的**：每篇最后的"动手"一节配有能直接运行的代码，文章里贴的输出都是真实跑出来的。

![从 Token 到 Agent 学习地图](assets/00-learning-map.png)

## 适合谁读

- 用过 ChatGPT、Cursor、Claude Code 这类工具，想弄明白背后是怎么回事的人
- 准备做 AI 应用或 Agent 的开发者：不想只会调 API，想知道 RAG、Function calling、Agent 是怎么运作的，出了问题知道该动哪里

门槛不高：中学数学就够；会一点 Python，能跑一跑选读的代码，更好。

## 目录

建议从开篇读起，按顺序往下读；每篇也尽量做到单独能读懂。

- [00 开篇：从大模型到 Agent，一共五站](articles/00-learning-map.md)

**第 1 站：大模型的本质（01–08）**

- [01 预测下一个 token：大模型的回答是怎么写出来的？](articles/01-next-token.md)
- [02 分词与 BPE：为什么"有没有"是一块，"三体"却要拆开？](articles/02-tokenization-bpe.md)
- [03 Embedding：一个字都不一样，模型怎么知道意思相近？](articles/03-embedding.md)
- [04 模型怎么"学"：几亿个随机数，是怎么被调对的？](articles/04-how-models-learn.md)
- [05 注意力：模型怎么知道"这样的"指的是《三体》？](articles/05-attention.md)
- [06 位置编码与多头注意力：模型怎么分清"谁问谁"？](articles/06-position-multihead.md)
- [07 把零件拼成一个 GPT：一句话从进去到出来，经历了什么？](articles/07-build-gpt.md)
- [08 KV 缓存：为什么第一个字要等一会儿，后面的字却蹦得很快？](articles/08-kv-cache.md)
- [第 1 站小结：一张图看懂大模型的本质](articles/station1-summary.md)

**第 2 站：从续写到助手（09–14）**

- [09 SFT 与对话模板：只会续写的模型，怎么学会回答问题？](articles/09-sft.md)
- [10 奖励模型与 RLHF：没有标准答案，怎么教模型"答得更好"？](articles/10-rlhf.md)
- [11 DPO：不要奖励模型，能直接拿"A 比 B 好"来训练吗？](articles/11-dpo.md)
- [12 GRPO 与 DeepSeek-R1：模型怎么自己学会"先想再答"？](articles/12-grpo-r1.md)
- [13 LoRA：只改不到 1% 的参数，凭什么也能微调大模型？](articles/13-lora.md)
- [14 量化：怎么把大模型装进自己的电脑？](articles/14-quantization.md)
- [第 2 站小结：一张图看懂大模型怎么练成助手](articles/station2-summary.md)

**第 3 站：让模型按要求干活（15–18）**

- [15 Prompt 不是玄学：换一种问法，模型内部变了什么？](articles/15-prompt.md)
- [16 结构化输出：怎么让模型吐出程序能用的 JSON？](articles/16-structured-output.md)
- [17 RAG（上）：怎么让模型照着你的资料回答？](articles/17-rag-basics.md)
- [18 RAG（下）：资料找不准，怎么一步步调准？](articles/18-rag-advanced.md)
- [第 3 站小结：Prompt、RAG、微调，到底该选哪个？](articles/station3-summary.md)

**第 4 站：让模型用上工具（19–21）**

- [19 Function calling：模型到底"调用"了什么？](articles/19-function-calling.md)
- [20 工具接口设计：模型为什么会选错工具？](articles/20-tool-design.md)
- [21 MCP：工具写一次，怎么让哪个 AI 应用都能用？](articles/21-mcp.md)
- [第 4 站小结：一张图看懂模型怎么用上工具](articles/station4-summary.md)

**第 5 站：Agent 工程（22–26）**

- [22 Agent 循环：怎么让模型自己一步步把一件事办完？](articles/22-agent-loop.md)
- [23 工作流还是 Agent：路线该由谁来定？](articles/23-workflow-or-agent.md)
- [24 Agent 的记忆：模型什么都记不住，它怎么"记得"你？](articles/24-memory.md)
- [25 Harness：同一个模型，换个"外壳"为什么表现天差地别？](articles/25-harness.md)
- [26 Agent 怎么评估：跑一遍全对，就算靠谱了吗？](articles/26-agent-eval.md)
- [第 5 站小结：一张图看懂 Agent 工程](articles/station5-summary.md)

## 运行代码

代码按篇放在 [`code/`](code/) 下，目录名和文章编号对应，比如 22 篇的代码在 `code/22-agent-loop/`。每个脚本开头的说明里写了怎么运行、大概要多久。

**环境**：Python 3（测试用的是 3.14）。

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows：.venv\Scripts\activate
pip install -r requirements.txt
```

**两类实验**

- **拆开模型看内部**（主要在第 1、2 站）：用开源的 Qwen2.5 小模型，笔记本电脑的 CPU 就能跑。第一次运行会从 Hugging Face 自动下载模型（0.5B 约 1 GB，1.5B 约 3 GB）。国内下载慢的话，可以先设置镜像：`export HF_ENDPOINT=https://hf-mirror.com`。
- **调用大模型做应用**（主要在第 3–5 站）：用 DeepSeek 的 API，需要先在 [DeepSeek 开放平台](https://platform.deepseek.com/) 申请一个 API key：

  ```bash
  export DEEPSEEK_API_KEY=你的key
  ```

  这部分只用 Python 标准库发请求，不装依赖也能跑。

**注意**：大模型每次的回答不完全一样，你跑出来的文字可能和文章里略有出入，但文章讲的现象和结论应该能复现。

## 许可证

[MIT](LICENSE)
