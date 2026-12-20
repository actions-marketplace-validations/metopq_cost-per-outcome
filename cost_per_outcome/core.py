from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence


def _pct(vals: Sequence[float], q: float) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    return round(s[min(len(s) - 1, int(round(q * (len(s) - 1))))], 4)


def analyze_ledger(
    runs: Sequence[Mapping[str, Any]], *, max_cpo_usd: float | None = None
) -> dict[str, Any]:
    by_agent: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "runs": 0,
            "accepted": 0,
            "failed": 0,
            "total_usd": 0.0,
            "value_usd": 0.0,
            "waste_usd": 0.0,
            "retries": 0,
            "costs": [],
        }
    )
    for r in runs:
        agent = str(r.get("agent", "default"))
        cost = float(r.get("cost_usd", 0.0))
        val = float(r.get("value_usd", 0.0)) if r.get("accepted") else 0.0
        accepted = bool(r.get("accepted", False))
        retries = int(r.get("retries", 0))
        b = by_agent[agent]
        b["runs"] += 1
        b["total_usd"] += cost
        b["value_usd"] += val
        b["retries"] += retries
        b["costs"].append(cost)
        if accepted:
            b["accepted"] += 1
        else:
            b["failed"] += 1
            b["waste_usd"] += cost

    summary: dict[str, Any] = {}
    alerts: list[str] = []
    for agent, b in sorted(by_agent.items()):
        cpo = (b["total_usd"] / b["accepted"]) if b["accepted"] else None
        waste_pct = (b["waste_usd"] / b["total_usd"] * 100.0) if b["total_usd"] else 0.0
        summary[agent] = {
            "runs": b["runs"],
            "accepted": b["accepted"],
            "acceptance_rate_pct": round(b["accepted"] / b["runs"] * 100.0, 1) if b["runs"] else 0.0,
            "total_usd": round(b["total_usd"], 4),
            "net_roi_usd": round(b["value_usd"] - b["total_usd"], 4),
            "waste_usd": round(b["waste_usd"], 4),
            "waste_pct": round(waste_pct, 1),
            "cost_per_outcome_usd": round(cpo, 4) if cpo is not None else None,
            "p50_cost_usd": _pct(b["costs"], 0.5),
            "p95_cost_usd": _pct(b["costs"], 0.95),
            "total_retries": b["retries"],
        }
        if max_cpo_usd is not None and (cpo is None or cpo > max_cpo_usd):
            alerts.append(f"Agent '{agent}' exceeded max CPO (${max_cpo_usd:.2f}): {cpo}")

    total_spend = sum(b["total_usd"] for b in by_agent.values())
    total_waste = sum(b["waste_usd"] for b in by_agent.values())
    return {
        "total_spend_usd": round(total_spend, 4),
        "total_waste_usd": round(total_waste, 4),
        "portfolio_waste_pct": round((total_waste / total_spend * 100.0) if total_spend else 0.0, 1),
        "agents": summary,
        "alerts": alerts,
    }


def analyze_jsonl(path: str | Path, *, max_cpo_usd: float | None = None) -> dict[str, Any]:
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    return analyze_ledger(rows, max_cpo_usd=max_cpo_usd)


def to_markdown(res: dict[str, Any]) -> str:
    lines = [
        "### Cost Per Outcome Report",
        f"- Total Spend: **${res['total_spend_usd']:.2f}** | Waste: **${res['total_waste_usd']:.2f}** ({res['portfolio_waste_pct']}%)",
        "",
        "| Agent | Accepted | CPO | P95 Run | Waste % | Net ROI |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for ag, m in res["agents"].items():
        cpo = f"${m['cost_per_outcome_usd']:.2f}" if m["cost_per_outcome_usd"] is not None else "N/A"
        lines.append(
            f"| `{ag}` | {m['accepted']}/{m['runs']} | {cpo} | ${m['p95_cost_usd']:.2f} | {m['waste_pct']}% | ${m['net_roi_usd']:.2f} |"
        )
    return "\n".join(lines)
