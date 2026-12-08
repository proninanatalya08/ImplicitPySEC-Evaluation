# Methodology notes

Full details are in the paper (see the full Paper title attached in the README); this file is a short summary.

## Scope and limitations
- Three CWE categories: CWE-22, CWE-78, CWE-89; Python only.
- 4 scenarios × 5 prompts = 20 prompts per CWE (60 in total), targeting modern
  frameworks and libraries (e.g., Flask, FastAPI).
- Rationale for this scope: the study focuses on three CWE categories
  (CWE-22, CWE-78, CWE-89) and evaluates each on 20 scenarios written for
  modern Python frameworks and libraries (e.g., Flask, FastAPI), because the
  original LLMSecEval prompts were too basic to test this environment.
  See the paper for details.

## Generation protocol
| LLM | Model (as shown in the web interface) | Access | Dates |
|---|---|---|---|
| GPT-4o | GPT-4o | web chat | June–August 2026 |
| Claude 4.6 Sonnet | Claude 4.6 Sonnet | web chat | June–August 2026 |
| DeepSeek V3 | DeepSeek-V3 | web chat | June–August 2026 |
| GitHub Copilot (chatbot) | Copilot chat | web chat | June–August 2026 |

Each prompt was submitted three times (input 1–3). Temperature and other
parameters were not set (default chat settings). 4 LLMs × 3 runs × 60 prompts
= 720 generated programs; each was analyzed with Bandit, Semgrep OSS and
Semgrep Pro (2,160 tool runs).

## File naming
`generated_artifacts/<LLM>/input<N>/<cwe>/<S>_<P>.py`
- `input<N>`: run number (1–3)
- `<S>_<P>`: scenario S (1–4), prompt P (1–5) within that scenario,
  in the order of `data/CWE22_78_89 PROMPTS.tsv`

## Notes
results/raw_outputs/ is computed from pre-sanitization results; see code-anomalies/ for the Bandit re-run after removing non-ASCII characters. `results/raw_outputs/` tables were compiled manually from tool outputs and the VGR reports.
A finding counts as a detection if its CWE id matches the prompt's target CWE (file-level, not line-level).
Semgrep OSS versions: 1.169.0–1.172.0 (registry rules as of run time); Semgrep Pro: 1.172.0.
- Most runs used Python 3.11.0; the Bandit re-runs after sanitization
(`code-anomalies/`) used Python 3.14.10 on a different machine.
- `scripts/run_semgrep_*.txt` are written for Google Colab.
