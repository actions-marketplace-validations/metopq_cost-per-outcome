# cost-per-outcome

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](#installation)
[![FinOps Ready](https://img.shields.io/badge/FinOps-Outcome%20Unit%20Economics-green.svg)](#mathematical-unit-economics-model)

**Institutional Outcome-Based AI Agent FinOps Engine & CI Budget Gate.**

`cost-per-outcome` translates raw agent execution JSONL logs into CFO-grade **Cost-Per-Successful-Outcome (CPO)** unit economics, failure-burn metrics, latency percentiles, and hard CI budget alerts—with **zero external dependencies**.

---

## Executive Summary & FinOps Gap

Tracking raw LLM token spend hides whether agents actually *deliver business outcomes*:
- **87% blind spot:** Only **13%** of enterprises can report last month's AI agent costs on demand—**87%** cannot ([Klique 2026–2027 State of Enterprise AI Survey](https://klique.ai/the-control-gap-2026-2027/)).
- **Wasted retry burn:** A cheap model that takes 8 failed loops costs *more per resolved ticket* than a stronger model that resolves it on attempt 1.
- **Agentic token surge:** Agentic workloads surged from **3%** to **76%** of enterprise output tokens between Nov 2025 and Nov 2026 ([OpenAI, Dec 2026](https://openai.com/index/enterprise-ai-in-2027/)).

`cost-per-outcome` shifts governance from vanity token counters to **real economic yield per task**.

---

## Analytics Architecture

```mermaid
flowchart LR
    Logs["Agent Execution Ledger\n(JSONL: cost, latency, outcome)"] --> Parser["JSONL Stream Parser\n(analyze_jsonl)"]
    Parser --> Agg["Unit Economics Engine\n(analyze_ledger)"]
    Agg --> CPO["Cost Per Successful Outcome\n(Total Spend / Successes)"]
    Agg --> Waste["Failure & Retry Burn\n(Spend on Non-Success Runs)"]
    Agg --> Lat["Tail Latency Percentiles\n(p50 / p95 / p99)"]
    CPO --> Alert["Budget Gate Check\n(--max-cpo USD)"]
    Alert --> Out["JSON or Markdown Report\n(Exit 1 on Breach)"]
```

---

## Mathematical Unit Economics Model

Given an execution ledger of $N$ agent runs where run $i$ incurs cost $c_i \ge 0$, latency $\ell_i$, and binary outcome indicator $y_i \in \{0, 1\}$:

1. **Total Spend:**
   $$C_{\text{total}} = \sum_{i=1}^{N} c_i$$

2. **Outcome Success Rate:**
   $$r = \frac{1}{N}\sum_{i=1}^{N} y_i$$

3. **Cost Per Successful Outcome (CPO):**
   $$\text{CPO} = \frac{C_{\text{total}}}{\sum_{i=1}^{N} y_i}$$

   Crucially, the numerator includes **failed, aborted, and retried runs** so wasted spend is never hidden from finance teams.

4. **Budget Threshold Enforcement:**
   Triggers a hard alert (exit code `1`) whenever `--max-cpo` is set and $\text{CPO} > \text{CPO}_{\max}$.

5. **Percentile Latency Estimator:**
   `_pct(values, q)` computes non-parametric tail latency summaries without requiring NumPy or SciPy.

---

## Installation

```bash
git clone https://github.com/metopq/cost-per-outcome.git
cd cost-per-outcome
pip install -e .
```

Requires **Python 3.10+**. Zero third-party dependencies.

---

## Complete CLI Reference

| Command | Purpose | Exit Code |
| :--- | :--- | :--- |
| `cost-per-outcome <ledger.jsonl> [--max-cpo USD] [--format json\|markdown]` | Compute outcome-based FinOps metrics and check budget alerts | `0` ok, `1` alert triggered |

### Quick CLI Example

```bash
cost-per-outcome examples/ledger.jsonl --max-cpo 0.75 --format markdown
```

---

## Python SDK Reference

All public symbols in `cost_per_outcome.core`:

- `analyze_ledger(records, max_cpo_usd=None) -> dict` — Computes totals, outcome efficiency, CPO, latency percentiles, and budget `alerts` from an in-memory iterable of dicts.
- `analyze_jsonl(path, max_cpo_usd=None) -> dict` — Streams a JSONL ledger file directly into `analyze_ledger`.
- `to_markdown(result) -> str` — Renders a clean Markdown executive FinOps summary table.

```python
from cost_per_outcome.core import analyze_jsonl, to_markdown

summary = analyze_jsonl("examples/ledger.jsonl", max_cpo_usd=0.75)
print(to_markdown(summary))
if summary["alerts"]:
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

## Enterprise Governance Alignment

| FinOps Metric | Executive Owner | Governance Standard | Decision Trigger |
| :--- | :--- | :--- | :--- |
| Cost Per Successful Outcome (CPO) | CFO / FinOps Lead | `FinOps-Control-01` | Re-route model or optimize prompt |
| Failure / Non-Success Burn | VP Engineering | `NIST AI RMF MG2` | Fix retry loops or tool timeouts |
| Tail Latency (p95) | SRE / Platform | SLO Error Budgets | Scale inference or cap max steps |

---

## Threat Model & Suite Integration

- **In Scope:** Deterministic unit-economics calculation, JSONL log aggregation, budget-breach CI gating, executive Markdown reporting.
- **Out of Scope:** Live cloud billing API polling, invoice reconciliation, payment method management.
- **Enterprise AI Governance Suite:** Pair with [`agent-passport`](https://github.com/metopq/agent-passport), [`a2a-guard`](https://github.com/metopq/a2a-guard), [`shadow-ai-scan`](https://github.com/metopq/shadow-ai-scan), and [`eval-gate`](https://github.com/metopq/eval-gate).

## Security & License

See [SECURITY.md](SECURITY.md) for responsible disclosure. MIT © 2026 Rashid ([metopq](https://github.com/metopq)).
