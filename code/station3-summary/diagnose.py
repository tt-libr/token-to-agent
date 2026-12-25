"""第 3 站小结动手：书店助手答错了，先做一个小实验——把需要的资料手动贴进去，再问一次。

  贴了就答对了    → 它会答，只是缺资料：交给 RAG，已经用了 RAG 就去查检索
  贴了还是不合要求 → 不是缺资料：先把要求写清楚
  要的是实时数据   → 资料柜里本来就没有，贴什么都没用：交给第 4 站的工具调用

运行（项目根目录，先 export DEEPSEEK_API_KEY=你的key）：
  python code/station3-summary/diagnose.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "common"))
from deepseek import chat  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data"
books = json.loads((DATA / "books.json").read_text(encoding="utf-8"))
rules = {r["id"]: r["text"] for r in json.loads((DATA / "store_rules.json").read_text(encoding="utf-8"))}


def book_line(b):
    return f"《{b['title']}》是{b['author']}写的{b['category']}，{b['price']:g} 元，店里还有 {b['stock']} 本。{b['intro']}"


def ask(question, docs=None, extra=""):
    """docs 为空就直接问；否则把资料手动贴进系统提示词再问。extra 是额外写清的要求。"""
    system = "你是「街角书店」的线上店员。"
    if docs:
        system += "请根据下面<资料>里的内容回答顾客的问题，资料里没有的就说不清楚。" + extra
        system += "\n\n<资料>\n" + "\n".join(docs) + "\n</资料>"
    answer, _ = chat([{"role": "system", "content": system}, {"role": "user", "content": question}])
    return answer


def show(label, answer):
    titles = [b["title"] for b in books if b["title"] in answer]
    print(f"  {label}（{len(re.findall(r'[一-鿿]', answer))} 个字，提到店里的书 {len(titles)} 本）：")
    print("    " + answer.replace("\n\n", "\n").replace("\n", "\n    "))


ALL_BOOKS = [book_line(b) for b in books]

print("【一】周一下午去店里，能买到《三体》吗？")
q = "周一下午去店里，能买到《三体》吗？"
show("直接问", ask(q))
show("手动贴上营业时间和《三体》那两块", ask(q, [rules["R01"], book_line(books[0])]))

print("\n【二】有没有像《三体》这样的科幻小说？")
q = "有没有像《三体》这样的科幻小说？"
show("贴上全部书目", ask(q, ALL_BOOKS))
show("贴上全部书目，再写清要求", ask(q, ALL_BOOKS, "只推荐店里有货、顾客没提到的书，最多两本，每本一句话说清为什么像，不要列清单。"))

print("\n【三】我上周订的《流浪地球》到了吗？")
q = "我上周订的《流浪地球》到了吗？"
show("贴上全部书目和店铺规定", ask(q, ALL_BOOKS + list(rules.values())))
