"""Rebuild both landing pages, both reports and the standalone evidence cards."""
import csv
import hashlib
import re
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "01_发给模型.md"
EXPECTED = "e86b007ad3cc82c1d419a4f677774bd4dd52cd1b456f997cf473992779f12b38"
ITEMS = {f"R{i}" for i in range(1, 8)}
LABELS = {"答到": "Complete", "部分": "Partial", "遗漏": "Omitted", "错误": "Error", "无依据": "Unsupported"}
HEADER = ["ID", "Model", "Complete", "Partial", "Omitted", "Required errors", "Extra unsupported", "Extra errors"]
ZH_HEADER = ["编号", "模型", "答到", "部分", "遗漏", "必答错误", "额外无依据", "额外错误"]


def markdown_table(headers, records):
    return "\n".join("| " + " | ".join(row) + " |" for row in
                     [headers, ["---"] * len(headers), *records])


def main():
    if hashlib.sha256(INPUT.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Input differs from the archived case")
    evidence = dict(re.findall(r"^\*\*(E\d+)\*\* (.+)$", INPUT.read_text(), re.M))
    with (ROOT / "03_评分记录.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    summary = []
    cards = []
    for model in "ABC":
        group = [r for r in rows if r["anon_id"] == model]
        required = [r for r in group if r["item_id"] in ITEMS]
        if len(required) != len(ITEMS) or {r["item_id"] for r in required} != ITEMS:
            raise ValueError(f"Incomplete or duplicate ratings for {model}")
        required_counts = Counter(r["label"] for r in required)
        extra_counts = Counter(r["label"] for r in group if r["item_id"] not in ITEMS)
        if required_counts.keys() - {"答到", "部分", "遗漏", "错误"} or extra_counts.keys() - {"错误", "无依据"}:
            raise ValueError("Unexpected review label")
        names = {r["model_name"] for r in group}
        if len(names) != 1:
            raise ValueError("Inconsistent model name")
        summary.append([model, names.pop(), f"{required_counts['答到']}/{len(required)}",
                        *[str(required_counts[k]) for k in ("部分", "遗漏", "错误")],
                        str(extra_counts["无依据"]), str(extra_counts["错误"])])
    for r in rows:
        model = r["anon_id"]
        if model not in ("A", "B", "C"):
            raise ValueError("Unexpected response ID")
        lo, hi = map(int, r["lines"].split("-"))
        lines = (ROOT / f"{model}.md").read_text().splitlines()
        if not 1 <= lo <= hi <= len(lines) or r["model_quote"] != "\n".join(lines[lo-1:hi]):
            raise ValueError(f"Quote mismatch: {model} {r['item_id']}")
        ids = r["evidence_ids"].split(",")
        excerpts = "".join(f"<p><b>{escape(k)}</b> {escape(evidence[k])}</p>" for k in ids)
        item = escape(r["item_id"])
        label = escape(r["label"])
        cards.append(f"""<details data-model="{model}" data-item="{item}"><summary>{model} · {item} · {label} / {LABELS[r['label']]}</summary>
<h3>逐字摘录 / Verbatim response</h3><small>{model}.md · Q{escape(r['question_no'])} · L{lo}–{hi}</small>
<pre lang="zh">{escape(r['model_quote'])}</pre><h3>评审摘要 / Review note</h3><p>{escape(r['rationale'])}</p>
<p>{escape(r['review_note_en'])}</p><h3>材料 / Source</h3>{excerpts}<p>{escape(r['change_condition'])}</p></details>""")
    for zh in (True, False):
        table = markdown_table(ZH_HEADER if zh else HEADER, summary)
        readme = ROOT.parent / ("README.zh-CN.md" if zh else "README.md")
        updated, count = re.subn(r"<!-- scores -->.*?<!-- /scores -->",
                                 lambda _: f"<!-- scores -->\n{table}\n<!-- /scores -->", readme.read_text(), flags=re.S)
        if count != 1:
            raise ValueError(f"Missing score table marker: {readme}")
        readme.write_text(updated)
        heading = "案例 01 · 评分报告" if zh else "Case 01 · Review report"
        detail = []
        for r in rows:
            ref = f"[{r['anon_id']}.md · Q{r['question_no']}]({r['anon_id']}.md) L{r['lines']}"
            detail.append([ref, r["item_id"], r["label"] if zh else LABELS[r["label"]],
                           r["evidence_ids"], r["rationale"] if zh else r["review_note_en"]])
        headers = ["原答", "条目", "判分", "依据", "评审摘要"] if zh else ["Response", "Item", "Rating", "Evidence", "Review note"]
        report = ROOT / ("04_汇总报告.md" if zh else "report.en.md")
        report.write_text(f"# {heading}\n\n[English](report.en.md) · [中文](04_汇总报告.md)\n\n{table}\n\n"
                          + markdown_table(headers, detail) + "\n")
    (ROOT / "05_证据对照卡.html").write_text(html_page(summary, cards))


def html_page(summary, cards, card_selector="details", extra_style=""):
    table = "".join("<tr>" + "".join(f"<td>{escape(v)}</td>" for v in row) + "</tr>" for row in summary)
    headings = "".join(f"<th>{cn}<br>{en}</th>" for cn, en in zip(ZH_HEADER, HEADER))
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>证据卡 / Evidence cards</title><style>
*{{box-sizing:border-box}}body{{font:16px/1.6 system-ui,sans-serif;color:#19303b;background:#faf9f6;max-width:1000px;margin:auto;padding:28px}}
details,section{{background:white;border:1px solid #d6dfdd;padding:16px;margin:12px 0;border-radius:8px}}summary{{cursor:pointer;font-weight:bold}}pre{{white-space:pre-wrap;font:inherit;border-left:3px solid #307369;padding:12px;background:#f5f8f6}}h3{{font-size:15px;color:#256158}}section{{overflow:auto}}td,th{{text-align:left;padding:6px}}button,select{{padding:6px}}{extra_style}</style>
<h1>案例 01 · Evidence cards</h1><p>一个案例，每个模型一次作答。 / One case, one response per model.</p>
<section><table><thead><tr>{headings}</tr></thead><tbody>{table}</tbody></table></section>
<label>模型 / Model <select id="model"><option value="">全部 / All</option>{''.join(f'<option>{m}</option>' for m in 'ABC')}</select></label>
<label>条目 / Item <select id="item"><option value="">全部 / All</option></select></label>
<button id="expand">展开 / Expand</button> <button id="collapse">折叠 / Collapse</button>{''.join(cards)}
<script>
const cards = [...document.querySelectorAll('{card_selector}')];
const model = document.querySelector('#model'), item = document.querySelector('#item');
for (const id of new Set(cards.map(c => c.dataset.item))) item.add(new Option(id,id));
function filter() {{ for (const card of cards) card.hidden = (model.value && model.value !== card.dataset.model) || (item.value && item.value !== card.dataset.item); }}
model.onchange = item.onchange = filter;
document.querySelector('#expand').onclick = () => cards.filter(c => !c.hidden).forEach(c => c.open = true);
document.querySelector('#collapse').onclick = () => cards.forEach(c => c.open = false);
</script></html>"""


if __name__ == "__main__":
    main()
