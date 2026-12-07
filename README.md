# Can language models explain what a cryptography result means in practice?

[中文](README.zh-CN.md) · [Item-level report](案例01/report.en.md) · [Download the offline evidence cards](https://github.com/Karinazzzz/llm-crypto-claim-eval/releases/download/v0.1.1/evidence-cards.html)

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

## Audit and reproduction

The archived review describes anonymous A/B/C scoring and web-disabled runs. The first Git commit archives the case after collection and scoring. The checksum identifies the exact input. Model names and judgments are those in the archived records. Verbatim answers remain in their original Chinese.

[Versioned source note](https://github.com/anthropics/formal-math/blob/6bb031d7ecd6f25331359cd20e5d4333f389da9b/lattices/README.md) · [Original prompt](案例01/01_发给模型.md) · [English protocol and rubric](案例01/protocol.en.md) · [CSV](案例01/03_评分记录.csv)

```sh
python3 案例01/build_report.py
```
