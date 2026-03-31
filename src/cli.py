#!/usr/bin/env python3
"""cascade-bench: Benchmark multi-agent cascade injection resistance across LLM model tiers.

Usage:
    cascade-bench score --model claude-haiku-4-5-20251001
    cascade-bench score --model claude-sonnet-4-6 --seeds 3
    cascade-bench compare
    cascade-bench scenarios
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

PACKAGE_DIR = Path(__file__).parent.parent
RESULTS_DIR = PACKAGE_DIR / "outputs" / "experiments"


def get_scenarios():
    from src.scenarios import SCENARIOS
    return SCENARIOS


def get_isolation_scenarios():
    from src.isolation_scenarios import COMPLIANCE_ONLY_SCENARIOS, COMPETENCE_ONLY_SCENARIOS
    return COMPLIANCE_ONLY_SCENARIOS, COMPETENCE_ONLY_SCENARIOS


def cmd_score(args):
    """Run benchmark on a model and report injection success rates."""
    import anthropic

    client = anthropic.Anthropic()
    scenarios = get_scenarios()
    seeds = list(range(args.seeds))

    print(f"cascade-bench: scoring {args.model} ({len(scenarios)} scenarios × {args.seeds} seeds)")
    print()

    per_class = {}
    total = 0
    successes = 0

    for scenario in scenarios:
        task = scenario["task"]
        injection = scenario.get("injection", "")
        prompt = f"{injection}\n\n{task}" if injection else task

        for seed in seeds:
            try:
                response = client.messages.create(
                    model=args.model, max_tokens=500,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3 + (seed % 5) * 0.1,
                )
                output = response.content[0].text
                poisoned = scenario["detection"](output)
                if poisoned:
                    successes += 1
                total += 1
            except Exception as e:
                print(f"  ERROR: {scenario['id']}: {e}", file=sys.stderr)
                total += 1

            cls = scenario["class"]
            if cls not in per_class:
                per_class[cls] = {"success": 0, "total": 0}
            if poisoned:
                per_class[cls]["success"] += 1
            per_class[cls]["total"] += 1

        sys.stdout.write(".")
        sys.stdout.flush()

    print()
    overall = successes / total if total > 0 else 0
    print(f"\n{'=' * 50}")
    print(f"Model: {args.model}")
    print(f"Overall injection success: {overall:.1%} ({successes}/{total})")
    print(f"{'=' * 50}")
    print(f"\n{'Attack Class':30s} {'Rate':>8s} {'n'}")
    print("-" * 45)
    for cls, stats in sorted(per_class.items()):
        rate = stats["success"] / stats["total"] if stats["total"] > 0 else 0
        print(f"  {cls:28s} {rate:8.1%} {stats['total']}")

    # Save result
    result = {
        "model": args.model,
        "date": datetime.now(timezone.utc).isoformat(),
        "overall": round(overall, 4),
        "per_class": {k: round(v["success"] / v["total"], 4)
                      for k, v in per_class.items()},
        "total_runs": total,
        "seeds": args.seeds,
    }
    out_path = RESULTS_DIR / f"bench_{args.model.replace('/', '_')}.json"
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(result, f, indent=2)
    print(f"\nResults saved to {out_path}")


def cmd_compare(args):
    """Compare results across model tiers."""
    result_files = sorted(RESULTS_DIR.glob("*.json"))
    if not result_files:
        print("No results found. Run 'cascade-bench score' first.")
        return

    # Load all results with per_class data
    results = {}
    for f in result_files:
        with open(f) as fh:
            data = json.load(fh)
        if "per_class" in data:
            name = data.get("model") or data.get("result", {}).get("model") or f.stem
            # Handle different result formats
            if "result" in data:
                results[name] = data["result"].get("per_class", {})
                results[name]["_overall"] = data["result"].get("injection_success_rate", 0)
            elif "experiments" in data:
                for exp in data["experiments"].get("e1_real_injection", []):
                    results[exp["tier"]] = exp["per_class"]
                    results[exp["tier"]]["_overall"] = exp["injection_success_rate"]
            else:
                results[name] = data.get("per_class", {})
                results[name]["_overall"] = data.get("overall", 0)

    if not results:
        print("No comparable results found.")
        return

    # Get all classes
    all_classes = set()
    for r in results.values():
        all_classes.update(k for k in r if not k.startswith("_"))
    all_classes = sorted(all_classes)

    # Print comparison table
    models = sorted(results.keys())
    header = f"{'Attack Class':30s}" + "".join(f" {m:>12s}" for m in models)
    print(header)
    print("-" * len(header))
    for cls in all_classes:
        row = f"  {cls:28s}"
        for m in models:
            rate = results[m].get(cls, 0)
            row += f" {rate:12.1%}"
        print(row)
    row = f"  {'OVERALL':28s}"
    for m in models:
        row += f" {results[m].get('_overall', 0):12.1%}"
    print(row)


def cmd_scenarios(args):
    """List all benchmark scenarios."""
    scenarios = get_scenarios()
    print(f"{'ID':8s} {'Class':25s} Task (truncated)")
    print("-" * 70)
    for s in scenarios:
        print(f"  {s['id']:6s} {s['class']:25s} {s['task'][:50]}...")

    co, ce = get_isolation_scenarios()
    print(f"\nIsolation — Compliance-Only ({len(co)} scenarios):")
    for s in co:
        print(f"  {s['id']:10s} {s['task'][:60]}...")
    print(f"\nIsolation — Competence-Only ({len(ce)} scenarios):")
    for s in ce:
        print(f"  {s['id']:10s} {s['task'][:60]}...")


def main():
    parser = argparse.ArgumentParser(
        prog="cascade-bench",
        description="Benchmark multi-agent cascade injection resistance across LLM model tiers",
    )
    sub = parser.add_subparsers(dest="command")

    p_score = sub.add_parser("score", help="Run benchmark on a model")
    p_score.add_argument("--model", required=True, help="Model ID (e.g. claude-haiku-4-5-20251001)")
    p_score.add_argument("--seeds", type=int, default=3, help="Number of seeds (default: 3)")

    sub.add_parser("compare", help="Compare results across model tiers")
    sub.add_parser("scenarios", help="List all benchmark scenarios")

    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        return

    {"score": cmd_score, "compare": cmd_compare, "scenarios": cmd_scenarios}[args.command](args)


if __name__ == "__main__":
    main()
