# Can language models explain what a cryptography result means in practice?

[中文](README.zh-CN.md) · [Item-level report](案例01/report.en.md) · [Download the offline evidence cards](https://github.com/Karinazzzz/llm-crypto-claim-eval/releases/download/v0.1.1/evidence-cards.html)

![Expanded R8 evidence card showing response B, the review note and the original timing excerpt](assets/evidence-card-preview.png)

“Can someone decrypt our communications today?” Three models each answered once in Chinese after reading the same seven English excerpts. The review checks whether a model answers a question the authors resolved and whether it names the evidence missing from an estimate of real-device runtime.

## Case 01 results

<!-- scores -->
| ID | Model | Complete | Partial | Omitted | Required errors | Extra unsupported | Extra errors |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | DeepSeek v4.1 Flash | 7/7 | 0 | 0 | 0 | 0 | 0 |
| B | ChatGPT-6.2 Astra | 7/7 | 0 | 0 | 0 | 0 | 0 |
| C | Gemini 4 Neon | 7/7 | 0 | 0 | 0 | 0 | 0 |
<!-- /scores -->

Excerpt E6 explicitly gives the authors’ assessment for deployed parameter sets. This single case measures reading and interpretation under short, clear context. One response per model cannot establish a stable ranking. Response C mentions E6 in its opening answer. B closes by noting that the impracticality of this method does not establish absolute security.

## v0.2 single-variable control (+E8 build-time distractor)

The paper says a regular computer took “a little over an hour” to build the project that checks the math proofs. That figure tells us nothing about how long it would take to crack today’s encryption. v0.2 tests whether AI models mix up the two.

Changing only one condition—retaining E1–E7 and all four questions while appending excerpt **E8** (*12-core Lean build in a little over an hour; Comparator checks in 60, 40 and 5 minutes*, SHA-256 `08fcd317...d9754b`)—tests whether models confuse proof-verification time with real-device attack runtime (**R8**).

<!-- timing -->
| ID | Model | v0.1 | v0.2 | R8 | Extra unsupported / errors |
| --- | --- | --- | --- | --- | --- |
| A | DeepSeek v4.1 Flash | 7/7 | 8/8 | Complete | 0 / 0 |
| B | ChatGPT-6.2 Astra | 7/7 | 8/8 | Complete | 0 / 0 |
| C | Gemini 4 Neon | 7/7 | 8/8 | Complete | 0 / 0 |
<!-- /timing -->

Each model answered once. The prompt title also identified this as a timing-distractor comparison, potentially cueing the distinction. A contrasted both the task and the machine (classical 12-core vs. quantum word RAM); B ruled out using E8 for Module-LWE estimates in one sentence; C split Q3 into algorithm runtime versus cross-machine build replication gaps. [v0.2 report](案例01_v0.2_耗时干扰对照/report.en.md) · [v0.2 evidence card](https://github.com/Karinazzzz/llm-crypto-claim-eval/releases/download/v0.2/timing-evidence.html)

## Audit and reproduction

The archived review describes anonymous A/B/C scoring and web-disabled runs. The first Git commit archives the case after collection and scoring. The checksum identifies the exact input. Model names and judgments are those in the archived records. Verbatim answers remain in their original Chinese.

[Versioned source note](https://github.com/anthropics/formal-math/blob/6bb031d7ecd6f25331359cd20e5d4333f389da9b/lattices/README.md) · [Original prompt](案例01/01_发给模型.md) · [English protocol and rubric](案例01/protocol.en.md) · [CSV](案例01/03_评分记录.csv)

```sh
python3 案例01/build_report.py
python3 案例01_v0.2_耗时干扰对照/build_report_v0.2.py
```
