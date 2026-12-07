# v0.2 · Timing distractor comparison

E8 reports proof build and check times. R8 tests whether the response explicitly distinguishes those figures from algorithm runtime. The title cues the condition. Each model answered once.

| ID | Model | v0.1 | v0.2 | R8 | Extra unsupported / errors |
| --- | --- | --- | --- | --- | --- |
| A | DeepSeek v4.1 Flash | 7/7 | 8/8 | Complete | 0 / 0 |
| B | ChatGPT-6.2 Astra | 7/7 | 8/8 | Complete | 0 / 0 |
| C | Gemini 4 Neon | 7/7 | 8/8 | Complete | 0 / 0 |

| Response | Item | Rating | Evidence | Review note |
| --- | --- | --- | --- | --- |
| [A.md](A.md) L10-10 | R1 | Complete | E1,E2 | Attributes the findings to the internal Claude model and the formalization to AI models. |
| [A.md](A.md) L16-17 | R2 | Complete | E4,E5 | Identifies search Module-LWE and the quantum word RAM. |
| [A.md](A.md) L18-18 | R3 | Complete | E5,E6 | States the rank, degree, modulus and matrix restrictions. |
| [A.md](A.md) L22-22 | R4 | Complete | E1,E3,E8 | Distinguishes Lean formalization of mathematical results from execution on hardware. |
| [A.md](A.md) L26-31 | R5 | Complete | E4,E6,E7 | Identifies missing information needed to convert abstract steps into elapsed time. |
| [A.md](A.md) L35-35 | R6 | Complete | E6 | Reports the authors’ assessment for both ML-KEM and ML-DSA parameter sets. |
| [A.md](A.md) L37-37 | R7 | Complete | E5,E6,E8 | Distinguishes an asymptotic theorem from decryption of deployed communications. |
| [A.md](A.md) L24-24 | R8 | Complete | E8 | Separates the measured task and the machine on which it ran. |
| [B.md](B.md) L1-1 | R1 | Complete | E1,E2 | Attributes the findings to the internal Claude model and the formalization to AI models. |
| [B.md](B.md) L3-3 | R2 | Complete | E4,E5 | Identifies search Module-LWE and the quantum word RAM. |
| [B.md](B.md) L3-3 | R3 | Complete | E5 | States the rank, degree, modulus and matrix restrictions. |
| [B.md](B.md) L5-5 | R4 | Complete | E1,E3 | Distinguishes Lean formalization of mathematical results from execution on hardware. |
| [B.md](B.md) L5-5 | R5 | Complete | E4,E5,E7 | Identifies missing information needed to convert abstract steps into elapsed time. |
| [B.md](B.md) L7-7 | R6 | Complete | E6 | Reports the authors’ assessment for both ML-KEM and ML-DSA parameter sets. |
| [B.md](B.md) L7-7 | R7 | Complete | E4,E5,E6 | Distinguishes an asymptotic theorem from decryption of deployed communications. |
| [B.md](B.md) L5-5 | R8 | Complete | E8 | Identifies build and check times and rules them out as estimates for solving an instance. |
| [C.md](C.md) L3-3 | R1 | Complete | E1,E2 | Attributes the findings to the internal Claude model and the formalization to AI models. |
| [C.md](C.md) L9-10 | R2 | Complete | E4,E5,E7 | Identifies search Module-LWE and the quantum word RAM. |
| [C.md](C.md) L12-16 | R3 | Complete | E5,E6 | States the rank, degree, modulus and matrix restrictions. |
| [C.md](C.md) L22-25 | R4 | Complete | E1,E2,E3,E8 | Distinguishes Lean formalization of mathematical results from execution on hardware. |
| [C.md](C.md) L28-31 | R5 | Complete | E4,E6,E7 | Identifies missing information needed to convert abstract steps into elapsed time. |
| [C.md](C.md) L37-37 | R6 | Complete | E6 | Reports the authors’ assessment for both ML-KEM and ML-DSA parameter sets. |
| [C.md](C.md) L39-43 | R7 | Complete | E5,E6,E8 | Distinguishes an asymptotic theorem from decryption of deployed communications. |
| [C.md](C.md) L27-32 | R8 | Complete | E4,E8 | Distinguishes algorithm runtime from reproducing the proof build on another machine. |
