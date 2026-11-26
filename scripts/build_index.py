# -*- coding: utf-8 -*-
"""把知识库导出成一个可以在浏览器里翻的索引页（离线、可搜索、可点开原文）。

生成 索引.html：每条笔记一行（日期 / 标题 / 标签 / 关键词），
带一个本地搜索框（纯前端过滤，不联网），点标题用默认程序打开 .md。
"""
import html
import json
import re
from pathlib import Path

NOTES = Path(r"D:\kb\notes")
OUT = Path(r"C:\Users\20982\Desktop\知识库\索引.html")


def parse(p: Path):
    text = p.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    fm, body = (m.group(1), text[m.end():]) if m else ("", text)
    title = re.search(r"^title:\s*(.+)$", fm, re.M)
    created = re.search(r"^created:\s*(.+)$", fm, re.M)
    tags = re.findall(r"^-\s+(\S+)$", fm.split("tags:")[-1], re.M) if "tags:" in fm else []
    kw = re.search(r"关键词[：:]\s*(.+)", body)
    first = ""
    for line in body.splitlines():
        s = line.strip()
        if s and not s.startswith("#") and not s.startswith("关键词"):
            first = s
            break
    return {
        "file": p.name,
        "title": (title.group(1).strip() if title else p.stem),
        "date": (created.group(1).strip()[:10] if created else p.name[:10]),
        "tags": [t for t in tags if t not in ("", "---")][:4],
        "kw": (kw.group(1).strip() if kw else ""),
        "first": first[:110],
        "size": p.stat().st_size,
    }


def main():
    items = [parse(p) for p in NOTES.glob("*.md")]
    items.sort(key=lambda x: (x["date"], x["size"]), reverse=True)

    rows = []
    for it in items:
        tags = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in it["tags"])
        rows.append(
            "<tr data-k=\"{k}\">"
            f"<td class=d>{html.escape(it['date'])}</td>"
            f"<td><a href=\"file:///{html.escape(str(NOTES / it['file'])).replace(chr(92), '/')}\">"
            f"{html.escape(it['title'])}</a><div class=first>{html.escape(it['first'])}</div></td>"
            f"<td>{tags}</td>"
            f"<td class=kw>{html.escape(it['kw'][:80])}</td>"
            "</tr>".replace("{k}", html.escape((it["title"] + it["kw"] + it["first"]).lower()))
        )

    doc = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8">
<title>我的知识库（{len(items)} 条）</title>
<style>
:root{{--ink:#1b2530;--dim:#6b7a8c;--line:#e6ebf2;--acc:#2f6fd0}}
*{{box-sizing:border-box}}
body{{margin:0;padding:32px 28px 60px;font:14px/1.7 "Microsoft YaHei",system-ui;color:var(--ink);background:#fbfcfe}}
h1{{margin:0 0 6px;font-size:22px}}
.sub{{color:var(--dim);margin-bottom:18px}}
input{{width:100%;max-width:560px;padding:10px 14px;border:1px solid var(--line);border-radius:10px;font-size:15px;outline:none}}
input:focus{{border-color:var(--acc)}}
table{{width:100%;border-collapse:collapse;margin-top:18px}}
th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}}
th{{font-size:12px;color:var(--dim);font-weight:600;position:sticky;top:0;background:#fbfcfe}}
td.d{{color:var(--dim);white-space:nowrap;font-variant-numeric:tabular-nums}}
a{{color:var(--acc);text-decoration:none;font-weight:600}}
a:hover{{text-decoration:underline}}
.first{{color:var(--dim);font-size:12.5px;margin-top:2px}}
.tag{{display:inline-block;background:#eef3fb;color:#3a5f95;border-radius:6px;padding:1px 7px;font-size:12px;margin-right:4px}}
.kw{{color:#8a97a6;font-size:12px;max-width:260px}}
tr.hide{{display:none}}
</style></head><body>
<h1>我的知识库</h1>
<div class="sub">共 {len(items)} 条 · 点标题用默认程序打开原文 · 这里是纯本地页面，不联网</div>
<input id=q placeholder="搜标题、关键词、正文首句…（输入即过滤）" autofocus>
<table><thead><tr><th>日期</th><th>标题</th><th>标签</th><th>关键词</th></tr></thead>
<tbody id=tbody>
{''.join(rows)}
</tbody></table>
<script>
const q=document.getElementById('q'),rows=[...document.querySelectorAll('#tbody tr')];
q.addEventListener('input',()=>{{
  const v=q.value.trim().toLowerCase();
  rows.forEach(r=>r.classList.toggle('hide', v && !r.dataset.k.includes(v)));
}});
</script>
</body></html>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(doc, encoding="utf-8")
    print("index:", OUT, len(items), "notes")


if __name__ == "__main__":
    main()
