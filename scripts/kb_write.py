# -*- coding: utf-8 -*-
"""kb-write —— 可靠地往 basic-memory 知识库写一条笔记

为什么要它：kb-add.cmd 走 cmd 的 %* 展开，多行文本（-Text）会被截断，
实测长笔记只剩「标题 + 第一行 + 关键词行」。这里改成**只传一个正文文件路径**，
参数永远是单行，不会被 cmd 咬断。

用法（正文放在工作区里的 .md 文件，UTF-8）：

    D:\\kb\\kb-write.cmd -Title "一句话结论" -Body "C:\\path\\正文.md" -Tags "dsh,skill"

正文文件里**必须**有一行 `关键词：词1 词2 词3`（中文关键词用空格分隔），否则中文搜不到。
写完后会自动跑 `reindex --search`。
"""
import argparse
import datetime
import re
import subprocess
import sys
from pathlib import Path

NOTES = Path(r"D:\kb\notes")
BM = Path(r"D:\kb\.venv\Scripts\basic-memory.exe")


def slug(text: str, limit: int = 60) -> str:
    s = re.sub(r"[\\/:*?\"<>|\n\r\t]+", "-", text).strip("- .")
    s = re.sub(r"\s+", "-", s)
    return s[:limit] or "note"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("-Title", required=True)
    ap.add_argument("-Body", required=True, help="正文 .md 路径（UTF-8）")
    ap.add_argument("-Tags", default="dsh", help="逗号分隔")
    ap.add_argument("-Date", default="", help="YYYY-MM-DD，默认今天")
    a = ap.parse_args()

    body_path = Path(a.Body)
    if not body_path.exists():
        print(f"找不到正文文件：{body_path}", file=sys.stderr)
        return 2
    body = body_path.read_text(encoding="utf-8").strip()
    if "关键词：" not in body:
        print("提醒：正文里没有「关键词：」行，中文可能搜不到（建议补一行）", file=sys.stderr)

    day = a.Date or datetime.date.today().isoformat()
    name = f"{day}-{slug(a.Title)}.md"
    dest = NOTES / name
    NOTES.mkdir(parents=True, exist_ok=True)

    tags = [t.strip() for t in a.Tags.split(",") if t.strip()]
    fm = ["---", f"title: {a.Title}", f"created: {day}",
          "tags:"] + [f"- {t}" for t in tags] + ["---", "", f"# {a.Title}", ""]
    dest.write_text("\n".join(fm) + body + "\n", encoding="utf-8")
    print("written:", dest, len(body), "chars")

    if BM.exists():
        r = subprocess.run([str(BM), "reindex", "--search", "-p", "dsh"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        tail = (r.stdout or "").strip().splitlines()[-2:]
        print("reindex:", " / ".join(tail) if tail else f"exit {r.returncode}")
    else:
        print("警告：没找到 basic-memory.exe，索引未重建", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
