# cost-per-outcome

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](#installation)
[![FinOps Ready](https://img.shields.io/badge/FinOps-Outcome%20Unit%20Economics-green.svg)](#formal-unit-economics-model)
[![CI: Passing](https://img.shields.io/badge/CI-Python%203.10%20%7C%203.11%20%7C%203.12-brightgreen.svg)](https://github.com/metopq/cost-per-outcome/actions)

**Institutional Outcome-Based AI Agent FinOps Engine & Automated CI Budget Gate.**

`cost-per-outcome` converts raw JSONL agent execution ledgers into CFO-grade **Cost-Per-Successful-Outcome (CPO)** unit economics, failure-burn ratios, tail latency percentiles, and hard CI budget breach alerts—with **zero external dependencies**.

---

## Executive Thesis & FinOps Blind Spot

Token dashboards measure *activity*, not *business value*:

- **87% blind spot:** Only **13%** of enterprises can report last month's AI agent costs on demand—**87%** cannot ([Klique 2026–2027 State of Enterprise AI Survey](https://klique.ai/the-control-gap-2026-2027/)).
- **Agentic token surge:** Agentic products rose from **3%** to **76%** of enterprise output tokens between Nov 2025 and Nov 2026 ([OpenAI, Dec 2026](https://openai.com/index/enterprise-ai-in-2027/)).
- **The cheap-model paradox:** A cheaper model requiring 6 retries at a 40% resolution rate often costs **more per resolved task** than a frontier model resolving it on attempt 1.

`cost-per-outcome` enforces real economic accountability across models, prompts, and autonomous workflows.

---

## FinOps Analytics Pipeline

```mermaid
flowchart LR
    Logs["Execution Ledger\n(JSONL: cost, latency, outcome)"] --> Stream["JSONL Stream Reader\n(analyze_jsonl)"]
    Stream --> Engine["Unit Economics Engine\n(analyze_ledger)"]
    Engine --> CPO["Cost Per Successful Outcome\n(All Spend / Successes)"]
    Engine --> Burn["Failure & Retry Burn\n(Non-Success Spend)"]
    Engine --> Tail["Tail Latency Percentiles\n(_pct: p50 / p95 / p99)"]
    CPO --> Gate["Budget Threshold Gate\n(--max-cpo USD)"]
    Gate --> Out["Executive Markdown / JSON\n(Exit 1 on Alert)"]
```

---

## Formal Unit Economics Model

For an execution ledger of $N$ agent runs where run $i$ records cost $c_i \ge 0$, latency $\ell_i$, and outcome indicator $y_i \in \{0, 1\}$:

1. **Total Fleet Spend:**
   $$C_{\text{total}} = \sum_{i=1}^{N} c_i$$

2. **Outcome Success Rate ($r$):**
   $$r = \frac{1}{N} \sum_{i=1}^{N} y_i$$

3. **Cost Per Successful Outcome (CPO):**
   $$\text{CPO} = \frac{C_{\text{total}}}{\sum_{i=1}^{N} y_i} = \frac{\bar{c}}{r}$$

   Notice the **failure amplification factor** $\frac{1}{r}$: cutting an agent's success rate from `80%` to `40%` **doubles** its effective CPO even if token prices stay flat.

4. **Wasted / Non-Success Burn:**
   $$C_{\text{waste}} = \sum_{i: y_i = 0} c_i$$

5. **Budget Gate Assertion:**
   Triggers a hard CI alert (exit code `1`) whenever `--max-cpo` is provided and $\text{CPO} > \text{CPO}_{\max}$.

---

## Decision Matrix for FinOps Reviews

| Symptom in Report | Likely Root Cause | Engineering Action |
| :--- | :--- | :--- |
| **Low token cost, high CPO** | High retry / failure rate ($r$ too low) | Upgrade model tier or tighten tool schemas |
| **High p95 latency, normal p50** | Tail runaway loops or rate limits | Cap max iterations (`sec_36_agent_loop_detect`) |
| **Rising $C_{\text{waste}}$** | Unvalidated tool calls failing late | Add pre-flight schema & identity checks |

---

## Installation & Verification

```bash
git clone https://github.com/metopq/cost-per-outcome.git
cd cost-per-outcome
pip install -e .
python3 -m unittest discover -s tests -v
```

Requires **Python 3.10+**. Zero third-party dependencies.

---

## Complete CLI Reference

| Command | Purpose | Exit Code |
| :--- | :--- | :--- |
| `cost-per-outcome <ledger.jsonl> [--max-cpo USD] [--format json\|markdown]` | Compute outcome-based unit economics and enforce max CPO | `0` ok, `1` alert |

```bash
cost-per-outcome examples/ledger.jsonl --max-cpo 0.75 --format markdown
```

---

## Python SDK Reference (`cost_per_outcome.core`)

- `analyze_ledger(records, max_cpo_usd=None) -> dict` — Aggregates totals, success rate, CPO, waste burn, latency percentiles, and `alerts`.
- `analyze_jsonl(path, max_cpo_usd=None) -> dict` — Streams a JSONL execution ledger into `analyze_ledger`.
- `to_markdown(result) -> str` — Produces an executive FinOps Markdown report.

```python
from cost_per_outcome.core import analyze_jsonl, to_markdown

res = analyze_jsonl("examples/ledger.jsonl", max_cpo_usd=0.75)
print(to_markdown(res))
if res["alerts"]:
    raise SystemExit(1)
```

---

## GitHub Actions Marketplace

```yaml
name: AI Agent FinOps Gate
on: [pull_request, push]

jobs:
  cpo-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: metopq/cost-per-outcome@v0.2.0
        with:
          ledger: examples/ledger.jsonl
          max_cpo: "0.75"
          format: markdown
```

---

## Governance & Compliance Mapping

| Metric | Owner | Control Reference | Operational SLA |
| :--- | :--- | :--- | :--- |
| Cost Per Successful Outcome | CFO / FinOps | `FinOps-Control-01` | Alert if $\text{CPO} > \text{CPO}_{\max}$ |
| Failure / Non-Success Burn | VP Engineering | `NIST AI RMF MG2` | Track weekly waste trend |
| Tail Latency (`p95`) | SRE / Platform | Error Budget Policy | Trigger model/cache review |

---

## Enterprise AI Governance Suite

Pair with [`agent-passport`](https://github.com/metopq/agent-passport) · [`a2a-guard`](https://github.com/metopq/a2a-guard) · [`shadow-ai-scan`](https://github.com/metopq/shadow-ai-scan) · [`eval-gate`](https://github.com/metopq/eval-gate) · [`enterprise-ai-50`](https://github.com/metopq/enterprise-ai-50) · [`numguard`](https://github.com/metopq/numguard)

## Security & License

See [SECURITY.md](SECURITY.md) for responsible disclosure. MIT © 2026 Rashid ([metopq](https://github.com/metopq)).
