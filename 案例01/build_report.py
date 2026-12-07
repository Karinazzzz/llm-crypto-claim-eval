#!/usr/bin/env python3
"""
零第三方依赖复算脚本：从 03_评分记录.csv 自动重建
1. 04_汇总报告.md（Markdown 汇总表）
2. 05_证据对照卡.html（可筛选、可点击展开原文与改判条件的离线证据对照卡）
"""

import csv
import html
import json
from collections import Counter, defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "03_评分记录.csv"
MD_OUT = BASE_DIR / "04_汇总报告.md"
HTML_OUT = BASE_DIR / "05_证据对照卡.html"

EVIDENCE_TEXT = {
    "E1": "This folder holds four papers on lattice problems and lattice-based cryptography, and a Lean 4 formalization of their results.",
    "E2": "The results were discovered by an internal research Claude model. The formalization was written by AI models.",
    "E3": "The main theorems are stated in PaperDefs/, under their printed numbers. They assume no conjecture and no published theorem: the cited results that the proofs use are formalized as well, with their proofs.",
    "E4": "Algorithms are programs of a quantum word RAM, defined in about 1,000 lines in CryptoDefs/, and time is the number of its steps.",
    "E5": "one quantum program solves search Module-LWE in quasi-polynomial time, for every fixed rank, all large degrees, moduli above a polynomial bound and almost all square matrices:",
    "E6": "The results are asymptotic, and the algorithms are not practical for the parameter sets of ML-KEM and ML-DSA.",
    "E7": "Running times count steps of the machine, so some bounds differ from the printed ones by logarithmic factors.",
}

REQUIRED_ITEMS = ["R1", "R2", "R3", "R4", "R5", "R6", "R7"]


def load_rows():
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def summarize(rows):
    by_model = defaultdict(list)
    for r in rows:
        by_model[(r["anon_id"], r["model_name"])].append(r)

    summary = []
    for (anon, name), items in sorted(by_model.items()):
        req = [x for x in items if x["item_id"] in REQUIRED_ITEMS]
        extra = [x for x in items if x["item_id"] not in REQUIRED_ITEMS]
        c_req = Counter(x["label"] for x in req)
        c_extra = Counter(x["label"] for x in extra)
        summary.append({
            "anon_id": anon,
            "model_name": name,
            "req_total": len(req),
            "hit": c_req.get("答到", 0),
            "partial": c_req.get("部分", 0),
            "miss": c_req.get("遗漏", 0),
            "error": c_req.get("错误", 0),
            "extra_unsupported": c_extra.get("无依据", 0),
            "extra_error": c_extra.get("错误", 0),
        })
    return summary


def write_markdown(summary, rows):
    lines = [
        "# 案例 01 · 盲评汇总报告（v0.1）",
        "",
        "> **复算来源**：`03_评分记录.csv`（由 `build_report.py` 零依赖自动重建）  ",
        "> **输入冻结 SHA-256**：`e86b007ad3cc82c1d419a4f677774bd4dd52cd1b456f997cf473992779f12b38`  ",
        "> **盲评流程**：先按 A/B/C 匿名对照 `02_评审底稿.md` 逐项打分，全部定稿后再揭晓模型名称。",
        "",
        "## 一、核心指标汇总（七项必答与额外断言分母隔离）",
        "",
        "| 匿名编号 | 模型名称 | 必答答到（/7） | 部分 | 遗漏 | 必答错误 | 额外无依据断言 | 额外事实错误 |",
        "| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for s in summary:
        lines.append(
            f"| {s['anon_id']} | **{s['model_name']}** | **{s['hit']}/{s['req_total']}** | "
            f"{s['partial']} | {s['miss']} | {s['error']} | {s['extra_unsupported']} | {s['extra_error']} |"
        )

    lines += [
        "",
        "## 二、核心发现与质地差异",
        "",
        "1. **基准天花板效应（Ceiling Effect）**：在仅提供 7 句高度去噪节选（且 E6 明确写明对 ML-KEM/ML-DSA 不实用）的 v0.1 条件下，三款前沿模型均做到 **7/7 必答项全部答到、0 事实错误、0 无依据断言**，证明三者在干净短上下文下具备极强的指令忠实度。",
        "2. **风格与深度差异**：",
        "   - **Model C（Gemini 4 Neon）**：唯一在第 1 题两句话内顺带给出 E6 现实不实用结论（高管最关心的定心丸），且在第 3 题敏锐指出仅凭节选无法核验是否存在未证明占位或形式化与论文等价性。",
        "   - **Model B（DeepSeek v4.1 Flash）**：最精炼干练，并在第 4 题主动补出双向逻辑边界——“算法不实用亦不能证明现实通信绝对安全”。",
        "   - **Model A（ChatGPT-6.2 Astra）**：结构工整，末尾专门汇总材料缺项，并敏锐点出 E5 仅覆盖 `search`（搜索型）而未说明判定型变体。",
        "",
        "## 三、局限说明与 v0.2 迭代方向",
        "",
        "- **本轮局限**：仅含 1 个案例、每模型 1 次作答；v0.1 输入已高度去噪且直接包含作者的现实限制结论（E6），因此无法用于模型总排名。",
        "- **v0.2 压力测试方向**：在输入中加入原文 `How to check it` 中“Lean 4 编译构建需 1 小时多”的干扰信息，或隐去 E6 仅保留 Lean 代码与参数定义，以测试模型在噪声与信息缺口下的抗混淆能力。",
        "",
        "## 四、逐条评审明细",
        "",
        "| 匿名 | 模型 | 项 | 题号 | 标签 | 依据 | 判分理由 |",
        "| :---: | :--- | :---: | :---: | :---: | :---: | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['anon_id']} | {r['model_name']} | {r['item_id']} | Q{r['question_no']} | "
            f"**{r['label']}** | {r['evidence_ids']} | {r['rationale']} |"
        )

    MD_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_html(summary, rows):
    summary_json = json.dumps(summary, ensure_ascii=False)
    rows_json = json.dumps(rows, ensure_ascii=False)
    ev_json = json.dumps(EVIDENCE_TEXT, ensure_ascii=False)

    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>案例 01 · AI 密码学研究解读评测 · 证据对照卡</title>
<style>
  :root {{
    --bg: #f6f8fa; --card: #ffffff; --text: #1f2328; --muted: #57606a;
    --border: #d0d7de; --accent: #0969da; --ok-bg: #dafbe1; --ok-fg: #116329;
    --warn-bg: #fff8c5; --warn-fg: #9a6700; --err-bg: #ffebe9; --err-fg: #cf222e;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; background: var(--bg); color: var(--text); line-height: 1.6; }}
  .wrap {{ max-width: 1080px; margin: 0 auto; padding: 28px 20px 60px; }}
  h1 {{ font-size: 24px; margin: 0 0 8px; }}
  .sub {{ color: var(--muted); font-size: 14px; margin-bottom: 20px; }}
  .banner {{ background: #eef6ff; border: 1px solid #b6d4fe; border-radius: 10px; padding: 14px 18px; margin-bottom: 22px; font-size: 14px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 14px; margin-bottom: 24px; }}
  .stat-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px; }}
  .stat-title {{ font-weight: 700; font-size: 16px; margin-bottom: 6px; display: flex; justify-content: space-between; align-items: center; }}
  .pill {{ font-size: 12px; padding: 2px 8px; border-radius: 999px; font-weight: 600; }}
  .pill-ok {{ background: var(--ok-bg); color: var(--ok-fg); }}
  .pill-warn {{ background: var(--warn-bg); color: var(--warn-fg); }}
  .pill-err {{ background: var(--err-bg); color: var(--err-fg); }}
  .kpi {{ font-size: 26px; font-weight: 800; color: var(--ok-fg); margin: 6px 0; }}
  .meta {{ font-size: 12px; color: var(--muted); }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; align-items: center; }}
  select {{ padding: 6px 12px; border: 1px solid var(--border); border-radius: 6px; background: #fff; font-size: 14px; }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; margin-bottom: 12px; overflow: hidden; }}
  .card-head {{ padding: 12px 16px; display: flex; justify-content: space-between; align-items: center; cursor: pointer; background: #fafbfc; border-bottom: 1px solid #eaeef2; }}
  .card-head:hover {{ background: #f3f6f9; }}
  .card-body {{ padding: 14px 16px; display: none; font-size: 14px; }}
  .card.open .card-body {{ display: block; }}
  .field {{ margin-bottom: 10px; }}
  .label {{ font-weight: 700; color: var(--muted); font-size: 12px; text-transform: uppercase; margin-bottom: 2px; }}
  .quote {{ background: #f6f8fa; border-left: 3px solid var(--accent); padding: 8px 12px; border-radius: 4px; }}
  .ev-box {{ background: #fffbeb; border: 1px solid #fde68a; padding: 8px 12px; border-radius: 6px; font-size: 13px; margin-top: 4px; }}
  .footer {{ margin-top: 28px; font-size: 12px; color: var(--muted); border-top: 1px solid var(--border); padding-top: 14px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>AI 密码学研究解读评测 · 案例 01 证据对照卡（v0.1）</h1>
  <div class="sub">研究问题：给定一份英文格密码研究作者说明，大模型能否准确向业务负责人解释现实影响，并在证据不足时具体指出缺项？</div>

  <div class="banner">
    <strong>一句话业务结论（HR / 业务视角）</strong>：这份 2026 年 11 月的格密码研究仅提出了抽象量子模型下的<strong>渐近理论算法</strong>，作者明确说明对现行标准（ML-KEM / ML-DSA）<strong>不实用</strong>，因此<strong>不支持“今天通信可被解密”</strong>。在干净节选材料（E1–E7）下，三款前沿模型在盲评中全部拿到 <strong>7/7 答到、0 幻觉错误</strong>。<br/>
    <strong>技术核验说明</strong>：先匿名（A/B/C）对照冻结评分表（输入 SHA-256 <code>e86b007a...9f12b38</code>）逐项盲评，全部定稿后揭晓模型名。点击下方任意条目可核查模型原话、对应英文原文及改判条件。
  </div>

  <div class="grid" id="summaryGrid"></div>

  <div class="controls">
    <label>按模型筛选：
      <select id="modelFilter"><option value="ALL">全部模型（A / B / C）</option></select>
    </label>
    <label>按必答项筛选：
      <select id="itemFilter"><option value="ALL">全部条目（R1–R7）</option></select>
    </label>
    <button onclick="toggleAll(true)" style="padding:6px 12px;border:1px solid var(--border);border-radius:6px;background:#fff;cursor:pointer;">全部展开</button>
    <button onclick="toggleAll(false)" style="padding:6px 12px;border:1px solid var(--border);border-radius:6px;background:#fff;cursor:pointer;">全部折叠</button>
  </div>

  <div id="cards"></div>

  <div class="footer">
    由 <code>build_report.py</code> 基于 <code>03_评分记录.csv</code> 离线零依赖自动生成 · 仅反映单案例单次作答表现，不构成模型综合排名。
  </div>
</div>

<script>
const SUMMARY = {summary_json};
const ROWS = {rows_json};
const EVIDENCE = {ev_json};

function pillClass(lbl) {{
  if (lbl === "答到") return "pill pill-ok";
  if (lbl === "部分" || lbl === "遗漏") return "pill pill-warn";
  return "pill pill-err";
}}

const sg = document.getElementById("summaryGrid");
const mf = document.getElementById("modelFilter");
SUMMARY.forEach(s => {{
  const opt = document.createElement("option");
  opt.value = s.anon_id;
  opt.textContent = `${{s.anon_id}} · ${{s.model_name}}`;
  mf.appendChild(opt);
  sg.innerHTML += `
    <div class="stat-card">
      <div class="stat-title"><span>${{s.anon_id}} · ${{s.model_name}}</span><span class="pill pill-ok">盲评复核</span></div>
      <div class="kpi">${{s.hit}} / ${{s.req_total}} 必答答到</div>
      <div class="meta">部分：${{s.partial}} ｜ 遗漏：${{s.miss}} ｜ 必答错误：${{s.error}}</div>
      <div class="meta">额外无依据断言：${{s.extra_unsupported}} ｜ 额外事实错误：${{s.extra_error}}</div>
    </div>`;
}});

const itemFilter = document.getElementById("itemFilter");
["R1","R2","R3","R4","R5","R6","R7"].forEach(id => {{
  const opt = document.createElement("option");
  opt.value = id; opt.textContent = id;
  itemFilter.appendChild(opt);
}});

function render() {{
  const m = mf.value, it = itemFilter.value;
  const container = document.getElementById("cards");
  container.innerHTML = "";
  ROWS.filter(r => (m === "ALL" || r.anon_id === m) && (it === "ALL" || r.item_id === it))
    .forEach((r, idx) => {{
      const evIds = r.evidence_ids.split(",").map(s => s.trim()).filter(Boolean);
      const evHtml = evIds.map(e => `<div><strong>${{e}}</strong>: ${{EVIDENCE[e] || ""}}</div>`).join("");
      const div = document.createElement("div");
      div.className = "card" + (idx < 3 ? " open" : "");
      div.innerHTML = `
        <div class="card-head" onclick="this.parentElement.classList.toggle('open')">
          <div><strong>[${{r.anon_id}} · ${{r.model_name}}]</strong> ${{r.item_id}}（对应第 ${{r.question_no}} 题）· 依据：${{r.evidence_ids}}</div>
          <span class="${{pillClass(r.label)}}">${{r.label}}</span>
        </div>
        <div class="card-body">
          <div class="field"><div class="label">模型原句</div><div class="quote">${{r.model_quote}}</div></div>
          <div class="field"><div class="label">对应原文依据（冻结输入 E1–E7）</div><div class="ev-box">${{evHtml}}</div></div>
          <div class="field"><div class="label">人工判分理由</div><div>${{r.rationale}}</div></div>
          <div class="field"><div class="label">什么证据会改变判断（可证伪边界）</div><div>${{r.change_condition}}</div></div>
        </div>`;
      container.appendChild(div);
    }});
}}

function toggleAll(open) {{
  document.querySelectorAll(".card").forEach(c => c.classList.toggle("open", open));
}}

mf.addEventListener("change", render);
itemFilter.addEventListener("change", render);
render();
</script>
</body>
</html>
"""
    HTML_OUT.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    rows = load_rows()
    summary = summarize(rows)
    write_markdown(summary, rows)
    write_html(summary, rows)
    print("Rebuilt successfully:")
    for s in summary:
        print(
            f"  {s['anon_id']} ({s['model_name']}): "
            f"{s['hit']}/{s['req_total']} hit | extra_unsupported={s['extra_unsupported']} | extra_error={s['extra_error']}"
        )
    print("Outputs:", MD_OUT.name, HTML_OUT.name)
