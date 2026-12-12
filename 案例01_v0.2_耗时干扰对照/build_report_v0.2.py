"""Rebuild the timing comparison and bilingual evidence viewer from both archives."""
import csv
import hashlib
import re
import sys
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "案例01"
sys.path.insert(0, str(BASE))
from build_report import LABELS, html_page, markdown_table


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


CARD_STYLE = """.audit{border-top:5px solid #176958;padding:24px 30px}.audit>summary{font-size:20px;color:#155b51}
.audit h3{margin:18px 0 4px}.audit p{margin:4px 0}.audit h3+p{font-size:18px}
.audit h3:nth-of-type(2)~p{background:#f1f5f4;padding:12px;font-size:15px}
.original{margin-bottom:0;background:#fafafa;font-size:14px}
"""


def main():
    prompt = ROOT / "01_发给模型_v0.2.md"
    if hashlib.sha256(prompt.read_bytes()).hexdigest() != "08fcd317c115eb754251d77b6e74a40bc66ad595470eb836db3b623f03d9754b":
        raise ValueError("Input checksum mismatch")
    evidence = dict(re.findall(r"^\*\*(E\d+)\*\* (.+)$", prompt.read_text(), re.M))
    baseline = read_rows(BASE / "03_评分记录.csv")
    rows = read_rows(ROOT / "03_评分记录_v0.2.csv")
    required = {f"R{i}" for i in range(1, 9)}
    summary, comparison, cards = [], [], []
    for anon in "ABC":
        group = [r for r in rows if r["anon_id"] == anon]
        old = [r for r in baseline if r["anon_id"] == anon and r["item_id"] in required-{"R8"}]
        names = {r["model_name"] for r in old + group}
        items = [r for r in group if r["item_id"] in required]
        if len(names) != 1 or len(old) != 7 or {r["item_id"] for r in items} != required or len(items) != 8:
            raise ValueError(f"Inconsistent attribution or incomplete scores for {anon}")
        name = names.pop()
        counts = Counter(r["label"] for r in items)
        extra = Counter(r["label"] for r in group if r["item_id"] not in required)
        if counts.keys()-{"答到","部分","遗漏","错误"} or extra.keys()-{"无依据","错误"}:
            raise ValueError("Unexpected rating")
        result = f"{counts['答到']}/8"
        summary.append([anon,name,result,*[str(counts[k]) for k in ("部分","遗漏","错误")],str(extra["无依据"]),str(extra["错误"])])
        rating = next(r["label"] for r in items if r["item_id"]=="R8")
        comparison.append([anon,name,f"{sum(r['label']=='答到' for r in old)}/7",result,rating,f"{extra['无依据']} / {extra['错误']}"])
    for r in rows:
        a=r["anon_id"]
        if a not in ("A","B","C"):
            raise ValueError("Unknown response")
        lo,hi=map(int,r["lines"].split("-"))
        lines=(ROOT/f"{a}.md").read_text().splitlines()
        if not 1<=lo<=hi<=len(lines) or r["model_quote"]!="\n".join(lines[lo-1:hi]):
            raise ValueError(f"Quote mismatch for {a} {r['item_id']}")
        item=escape(r["item_id"])
        excerpt="".join(f"<p>{k} · {escape(evidence[k])}</p>" for k in r["evidence_ids"].split(","))
        note = escape(r["review_note_en"])
        reason = escape(r["rationale"])
        cards.append(f"""<details class="audit" data-model="{a}" data-item="{item}">
<summary>{a} · {item}　 {escape(r['label'])} / {LABELS[r['label']]}</summary>
<h3>评审摘要 / Review note</h3><p>{reason}</p><p>{note}</p>
<h3>材料 / Source</h3>{excerpt}
<details class="original"><summary>逐字原答与改判条件 / Response and rubric · {a}.md L{lo}–{hi}</summary>
<pre lang="zh">{escape(r['model_quote'])}</pre><p>{escape(r['change_condition'])}</p></details></details>""")
    for zh in (True,False):
        table = markdown_table(["ID","模型" if zh else "Model","v0.1","v0.2","R8","额外无依据 / 错误" if zh else "Extra unsupported / errors"],
                               [r[:4]+[r[4] if zh else LABELS[r[4]],r[5]] for r in comparison])
        landing=ROOT.parent/("README.zh-CN.md" if zh else "README.md")
        updated,n=re.subn(r"<!-- timing -->.*?<!-- /timing -->",lambda _:f"<!-- timing -->\n{table}\n<!-- /timing -->",landing.read_text(),flags=re.S)
        if n!=1:raise ValueError("Missing comparison marker")
        landing.write_text(updated)
        details=[[f"[{r['anon_id']}.md]({r['anon_id']}.md) L{r['lines']}",r['item_id'],r['label'] if zh else LABELS[r['label']],r['evidence_ids'],r['rationale'] if zh else r['review_note_en']] for r in rows]
        body=markdown_table(["原答","条目","标签","依据","评审摘要"] if zh else ["Response","Item","Rating","Evidence","Review note"],details)
        title="耗时干扰对照" if zh else "Timing distractor comparison"
        note=("E8 记录证明构建与检查耗时。R8 检查回答是否明确区分该耗时与算法耗时。标题透露实验主题，每模型仅一份回答。" if zh else "E8 reports proof build and check times. R8 tests whether the response explicitly distinguishes those figures from algorithm runtime. The title cues the condition. Each model answered once.")
        (ROOT/("04_汇总报告_v0.2.md" if zh else "report.en.md")).write_text(f"# v0.2 · {title}\n\n{note}\n\n{table}\n\n{body}\n")
    page = html_page(summary, cards, card_selector="details.audit", extra_style=CARD_STYLE)
    page = page.replace("案例 01 · Evidence cards", "案例 01 v0.2 · 耗时干扰 / Timing comparison")
    (ROOT / "05_证据对照卡_v0.2.html").write_text(page)


if __name__=="__main__":
    main()
