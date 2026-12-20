from __future__ import annotations
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence

def analyze_ledger(runs: Sequence[Mapping[str, Any]], *, max_cpo_usd: float | None = None) -> dict[str, Any]:
    by_agent: dict[str, dict[str, Any]] = defaultdict(lambda: {"runs": 0, "accepted": 0, "failed": 0, "total_usd": 0.0, "waste_usd": 0.0, "retries": 0})
    for r in runs:
        agent = str(r.get("agent", "default"))
        cost = float(r.get("cost_usd", 0.0))
        accepted = bool(r.get("accepted", False))
        retries = int(r.get("retries", 0))
        b = by_agent[agent]
        b["runs"] += 1
        b["total_usd"] += cost
        b["retries"] += retries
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
            "waste_usd": round(b["waste_usd"], 4),
            "waste_pct": round(waste_pct, 1),
            "cost_per_outcome_usd": round(cpo, 4) if cpo is not None else None,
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
