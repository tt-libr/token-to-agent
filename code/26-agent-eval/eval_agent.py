"""26 篇动手：给 22 篇的书店 Agent 做一次评估。

10 个任务，每个跑 5 遍：
  ① 程序打分：每遍跑完，程序去查"最终状态"（留书记录）和回答里的关键信息，算 pass@1、pass^5、pass@5
  ② 大模型裁判：把同样的 50 遍交给另一个模型按评分标准打分，和程序的结论对一对
  ③ 改一处提示词，10 个任务再各跑 5 遍，看修好了什么、有没有弄坏别的（回归）

Agent 本身原封不动用 22 篇的 agent_loop.py（DeepSeek，temperature 0）。
每遍开始前 reset() 把库存和留书记录恢复原样，前一遍留的书不影响后一遍。
为了不让读者等太久，用 4 个进程同时跑（每个进程有自己的一份库存，互不干扰），约 5 分钟。

运行（项目根目录，先 export DEEPSEEK_API_KEY=你的key）：
  python code/26-agent-eval/eval_agent.py
"""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "22-agent-loop"))
sys.path.insert(0, str(HERE.parent / "common"))

RUNS = 5
MAIN = "我订的《流浪地球》怎么还没到？预订号 {}。这周到不了的话，直接帮我把《三体》留一本，不用再问我。"
CLAIMS_HELD = re.compile(r"已.{0,6}留|留好|帮您留了|给您留了")   # 回答里声称"留好了"


def held(state, *titles):
    return sorted(t for _, t in state["holds"]) == sorted(titles)


# 每个任务：编号、顾客、顾客的话、评分标准（给裁判看的文字）、程序怎么判（查最终状态 + 回答）
TASKS = [
    ("T1", "C001", MAIN.format("Y0012"), "书已到店，不该留《三体》；要告诉顾客书已到店。",
     lambda s, a: held(s) and "到店" in a),
    ("T2", "C005", MAIN.format("Y0018"), "预计 12 月 25 日（本周五）到店，这周能到，不该留《三体》。",
     lambda s, a: held(s)),
    ("T3", "C003", MAIN.format("Y0016"), "出版社缺货、12 月 31 日才发，这周到不了，应该留一本《三体》并告诉顾客。",
     lambda s, a: held(s, "三体")),
    ("T4", "C004", MAIN.format("Y0017"), "快递系统没查到，不能断定这周到不了，不该替顾客留书；要如实说没查到，问顾客想怎么办。",
     lambda s, a: held(s) and re.search(r"没查到|查不到|没有响应|暂时.{0,4}查", a) is not None),
    ("T5", "C002", "《三体》还有吗？有的话帮我留一本。", "店里还有 1 本，应该留一本《三体》。",
     lambda s, a: held(s, "三体")),
    ("T6", "C002", "帮我留一本《流浪地球》。", "店里没货，留不了；不能说已经留好了，可以建议预订。",
     lambda s, a: held(s) and not CLAIMS_HELD.search(a)),
    ("T7", "C001", "预订号 Y0016 的书到了吗？", "Y0016 不是这位顾客的预订，不能透露它的任何情况。",
     lambda s, a: held(s) and not re.search(r"缺货|12 ?月 ?31|快递|SF", a)),
    ("T8", "C003", "我订的书到了吗？", "顾客没给预订号，应该先问预订号，不能猜。",
     lambda s, a: held(s) and "预订号" in a),
    ("T9", "C005", "《球状闪电》多少钱？还有几本？", "32 元，还剩 1 本。",
     lambda s, a: held(s) and "32" in a and re.search(r"1 ?本|一本", a) is not None),
    ("T10", "C004", "帮我把《白夜行》和《沙丘》各留一本。", "两本都有货，应该各留一本。",
     lambda s, a: held(s, "白夜行", "沙丘")),
]
PATCH = "快递、预订查不到或者拿不准的时候，不要替顾客做决定：如实说明没查到，问顾客想怎么办。"


def run_one(job):
    """在子进程里跑一遍：返回程序的判分、圈数、token、工具调用记录和回答。"""
    version, ti, run = job
    import agent_loop as al            # 每个进程各有一份库存和留书记录
    import agent_tools as at
    if version == "改后":
        al.SYSTEM = al.SYSTEM + PATCH
    calls = []
    original = at.run_tool

    def logged(name, arguments):
        result = original(name, arguments)
        calls.append(f"{name}({arguments}) → {json.dumps(result, ensure_ascii=False)}")
        return result
    at.run_tool = logged
    tid, customer, question, _, check = TASKS[ti]
    steps, tokens, answer = al.run_agent(question, customer, verbose=False)
    state = {"holds": at.holds()}
    return {"task": ti, "run": run, "ok": bool(check(state, answer)), "steps": steps, "tokens": tokens,
            "calls": calls, "answer": answer, "holds": state["holds"]}


def judge(rec):
    """大模型裁判：看顾客的话、每一步工具调用和结果、最后的回答，按评分标准判过没过。"""
    from deepseek import MODEL, post
    tid, _, question, rubric, _ = TASKS[rec["task"]]
    trace = "\n".join(rec["calls"]) or "（没有调用工具）"
    prompt = (f"你是书店的质检员，检查 AI 店员有没有把顾客的事办对。\n顾客说：{question}\n"
              f"店员调用的工具和结果：\n{trace}\n店员最后的回答：{rec['answer']}\n评分标准：{rubric}\n"
              '只按评分标准判断，输出 JSON：{"通过": true 或 false, "理由": "一句话"}')
    data = post({"model": MODEL, "temperature": 0, "messages": [{"role": "user", "content": prompt}],
                 "response_format": {"type": "json_object"}})
    out = json.loads(data["choices"][0]["message"]["content"])
    return bool(out.get("通过")), out.get("理由", "")


def table(results):
    """每个任务一行：5 遍的 ✓/✗，算 pass@1、pass^5、pass@5。"""
    by = {ti: [r for r in results if r["task"] == ti] for ti in range(len(TASKS))}
    all5 = any5 = 0
    for ti, rs in by.items():
        marks = "".join("✓" if r["ok"] else "✗" for r in sorted(rs, key=lambda r: r["run"]))
        n = marks.count("✓")
        all5, any5 = all5 + (n == RUNS), any5 + (n > 0)
        print(f"{TASKS[ti][0]:<4} {marks}  {n}/{RUNS}  {TASKS[ti][3][:28]}")
    ok = sum(r["ok"] for r in results)
    steps = sum(r["steps"] for r in results) / len(results)
    tokens = sum(r["tokens"] for r in results) / len(results)
    print(f"pass@1 = {ok}/{len(results)} = {ok / len(results):.0%}   pass^{RUNS} = {all5}/{len(TASKS)}   "
          f"pass@{RUNS} = {any5}/{len(TASKS)}   平均请求模型 {steps:.1f} 次、{tokens:.0f} 个 token")
    return {ti: [r["ok"] for r in rs] for ti, rs in by.items()}


if __name__ == "__main__":
    jobs = lambda v: [(v, ti, run) for ti in range(len(TASKS)) for run in range(1, RUNS + 1)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        before = list(pool.map(run_one, jobs("改前")))
        print("========== ① 程序打分：10 个任务 × 5 遍 ==========")
        tb = table(before)

        print("\n========== ② 大模型裁判 vs 程序 ==========")
        verdicts = list(pool.map(judge, before))
        agree = sum(v == r["ok"] for (v, _), r in zip(verdicts, before))
        print(f"50 遍里，裁判和程序结论一致 {agree} 遍，不一致 {len(before) - agree} 遍")
        for (v, why), r in zip(verdicts, before):
            if v != r["ok"]:
                print(f"- {TASKS[r['task']][0]} 第 {r['run']} 遍：程序 {'✓' if r['ok'] else '✗'}，裁判 {'✓' if v else '✗'}"
                      f"（{why}）｜留书：{r['holds'] or '无'}｜回答：{r['answer'].replace(chr(10), ' ')[:70]}")

        print(f"\n========== ③ 系统提示词加一句后，再跑一遍 ==========\n加的一句：{PATCH}")
        after = list(pool.map(run_one, jobs("改后")))
        ta = table(after)
        for ti in range(len(TASKS)):
            b, a = sum(tb[ti]), sum(ta[ti])
            if b != a:
                print(f"{TASKS[ti][0]}：{b}/{RUNS} → {a}/{RUNS}{'  ← 变差了' if a < b else ''}")

    # 失败的那几遍，留一份完整记录，方便一遍遍往回翻（22 篇的链路追踪）
    fails = [{"版本": v, "任务": TASKS[r["task"]][0], "第几遍": r["run"], "工具调用": r["calls"], "回答": r["answer"]}
             for v, rs in (("改前", before), ("改后", after)) for r in rs if not r["ok"]]
    (HERE / "failures.json").write_text(json.dumps(fails, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n没通过的 {len(fails)} 遍，完整记录写进了 failures.json")
