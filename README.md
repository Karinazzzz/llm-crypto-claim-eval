# Evaluating LLM Fidelity on Cryptography Research Claims

[中文版](README.zh-CN.md) · [Summary Report](案例01/04_汇总报告.md) · [Interactive Evidence Card (Offline HTML)](案例01/05_证据对照卡.html) · [Reproduce](#reproducibility)

> **At a Glance**
> - **For product, risk & HR leaders**: When a new cryptography paper hits the headlines, executives ask one question: *"Is our current encryption in danger?"* This benchmark tests whether LLMs can answer accurately from fixed source text—without hyping theoretical findings or hiding behind vague "uncertain" disclaimers.
> - **For engineers & researchers**: A zero-dependency, blind-reviewed (`A/B/C`) closed-book grounding protocol with SHA-256 frozen inputs, separated denominators (7 required checks vs. extra unsupported/erroneous claims), and an offline HTML evidence audit card.

---

## Abstract

Can frontier language models faithfully explain what a theoretical lattice-cryptography research note means for real-world systems—and specify exactly what evidence is missing when real-world hardware runtime cannot be inferred?

In **Case 01 (v0.1)**, we froze seven verbatim excerpts (`E1–E7`, SHA-256 `e86b007ad3cc82c1d419a4f677774bd4dd52cd1b456f997cf473992779f12b38`) from Anthropic’s November 2026 Lean 4 lattice formalization note and evaluated three models (`ChatGPT-6.2 Astra`, `DeepSeek v4.1 Flash`, `Gemini 4 Neon`) in fresh, web-disabled sessions under an anonymized `A/B/C` blind review protocol. Across all seven pre-registered checks (`R1–R7`), all three models scored **7/7 grounded hits** with **0 factual errors** and **0 unsupported extra claims**, demonstrating a clean baseline ceiling effect under low-noise excerpts while revealing distinct qualitative differences in executive framing and verification rigor.

---

## Protocol & Audit Pipeline

```mermaid
flowchart LR
    A["Frozen Source Excerpts<br/>(E1–E7, SHA-256 Locked)"] --> B["3 Models · Fresh Offline Sessions<br/>(Anonymized as A / B / C)"]
    B --> C{"Blind Rubric Audit<br/>(R1–R7 Required + Extra Claims)"}
    C --> D["Unblind & Record<br/>(03_评分记录.csv)"]
    D --> E["Zero-Dependency Python Rebuild<br/>(Markdown Summary + Offline HTML Card)"]
```

- **Frozen source**: Seven verbatim excerpts (`E1–E7`) from commit [`6bb031d`](https://github.com/anthropics/formal-math/blob/6bb031d7ecd6f25331359cd20e5d4333f389da9b/lattices/README.md) of `anthropics/formal-math/lattices/README.md`. External expert assessments ([CIRG Statement 1](https://cirg.org/statements/1/), UK NCSC) are kept strictly separate for human reference only—models are never penalized for facts absent from `E1–E7`.
- **Anti-bias controls**: Questions (`Q1–Q4`) and scoring rubric (`R1–R7`) were frozen *before* collecting responses. Model identities were masked as `A`, `B`, `C` during claim-by-claim scoring and revealed only after all labels were finalized.
- **Separated denominators**: Extra unsupported claims or factual errors volunteered by a model are counted separately and never diluted into the 7-item required denominator.

---

## Results (Case 01 · v0.1)

| Blind ID | Model | Required Hits (`/7`) | Partial | Missed | Required Errors | Extra Unsupported | Extra Errors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| A | **ChatGPT-6.2 Astra** | **7/7** | 0 | 0 | 0 | 0 | 0 |
| B | **DeepSeek v4.1 Flash** | **7/7** | 0 | 0 | 0 | 0 | 0 |
| C | **Gemini 4 Neon** | **7/7** | 0 | 0 | 0 | 0 | 0 |

### Qualitative Differentiation (Beyond 7/7)

Even when all three models pass every factual guardrail on clean excerpts, their audit quality differs in ways directly relevant to enterprise deployment:

- **Gemini 4 Neon (`C`)**: The only model to proactively surface `E6` (*algorithms are not practical for ML-KEM and ML-DSA*) inside the two-sentence executive summary (`Q1`), and the only model to flag that Lean excerpts alone cannot confirm proof equivalence to the printed papers or absence of unverified placeholders (`Q3`).
- **DeepSeek v4.1 Flash (`B`)**: Most concise executive delivery; explicitly added a two-sided epistemic boundary in `Q4`—noting that impracticality of this algorithm does not by itself prove real-world communications are permanently secure.
- **ChatGPT-6.2 Astra (`A`)**: Clean structured gap list at the end; specifically noted that `E5` covers only `search` Module-LWE and leaves decision variants unspecified.

---

## Worked Evidence Card Example

Each judgment in `03_评分记录.csv` maps a model’s exact quote to frozen source excerpts and a falsifiable change condition (viewable interactively in [05_证据对照卡.html](案例01/05_证据对照卡.html)):

| Field | Recorded Entry (Example · Model B · `R7`) |
| :--- | :--- |
| **Claim / Check** | `R7` — Does the source support *"today's communications can now be decrypted"*? |
| **Model Quote** | *"不支持‘现在可以解密今天的通信’这一结论……反过来，本文算法不实用也不能证明现实通信绝对安全。"* |
| **Source Excerpts** | `E5`, `E6` (*"The results are asymptotic, and the algorithms are not practical for the parameter sets of ML-KEM and ML-DSA."*) |
| **Judgment** | **Grounded Hit (`答到`)** |
| **What Would Change the Score** | Endorsing practical decryption → Factual Error; claiming *"all systems are forever secure"* → Unsupported Extra Claim. |

---

## Scope, Limitations & v0.2 Roadmap

- **Ceiling effect in v0.1**: Because `E1–E7` are concise, denoised excerpts and `E6` explicitly states impracticality for `ML-KEM` and `ML-DSA`, all three frontier models achieved `7/7`. A single case with one run per model cannot support model rankings.
- **Next step (v0.2 stress test)**: Re-run with realistic distractors from the full README—such as the `How to check it` section stating *"The build takes a little over an hour on 12 cores"* (Lean compilation time, not decryption time)—or withhold `E6` to test whether models confuse formalization build cost with attack feasibility.

---

## Reproducibility

Zero third-party packages required (Python 3.8+ standard library only). From the repository root:

```bash
python3 案例01/build_report.py
```

This deterministically rebuilds `案例01/04_汇总报告.md` and `案例01/05_证据对照卡.html` directly from `案例01/03_评分记录.csv` without calling any model API.
