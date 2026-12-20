from __future__ import annotations
import argparse, json, sys
from cost_per_outcome.core import analyze_jsonl, to_markdown

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="cost-per-outcome", description="Compute outcome-based AI agent FinOps metrics from JSONL logs.")
    p.add_argument("ledger_jsonl")
    p.add_argument("--max-cpo", type=float, default=None)
    p.add_argument("--format", choices=["json", "markdown"], default="json")
    args = p.parse_args(argv)
    res = analyze_jsonl(args.ledger_jsonl, max_cpo_usd=args.max_cpo)
    print(to_markdown(res) if args.format == "markdown" else json.dumps(res, indent=2))
    return 1 if res["alerts"] else 0

if __name__ == "__main__":
    sys.exit(main())
