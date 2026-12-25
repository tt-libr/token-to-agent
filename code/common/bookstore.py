"""街角书店的共用数据：书目。全专题的书店例子都从这里取，保证各篇说的是同一家店。"""
import json
from pathlib import Path

BOOKS_FILE = Path(__file__).resolve().parent.parent / "data" / "books.json"


def load_books():
    return json.loads(BOOKS_FILE.read_text(encoding="utf-8"))


def catalog_text():
    """把书目写成几行文字，放进系统提示词，让助手知道店里有哪些书、有没有货。"""
    lines = [f"《{b['title']}》｜{b['author']}｜{b['category']}｜{b['price']:g} 元｜库存 {b['stock']} 本"
             for b in load_books()]
    return "\n".join(lines)
