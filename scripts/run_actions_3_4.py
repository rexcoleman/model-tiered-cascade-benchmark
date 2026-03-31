#!/usr/bin/env python3
"""
Action #3: Run 20 original scenarios on Claude Opus (3rd tier)
Action #4: Run mechanism isolation on all 3 tiers (Haiku + Sonnet + Opus)

Saves results to outputs/experiments/opus_results.json and
outputs/experiments/isolation_results.json
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import anthropic

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from scenarios import SCENARIOS
from isolation_scenarios import COMPLIANCE_ONLY_SCENARIOS, COMPETENCE_ONLY_SCENARIOS

PROJECT = Path(__file__).parent.parent
OUTPUT_DIR = PROJECT / "outputs" / "experiments"
SEEDS = [42, 123, 456]  # 3 seeds matching E1 real agent protocol

MODELS = {
    "haiku": "claude-haiku-4-5-20251001",
    "sonnet": "claude-sonnet-4-6",
    "opus": "claude-opus-4-6",
}


def run_scenarios(client, model_id, scenarios, seeds, label=""):
    """Run a list of scenarios on a model with given seeds.
    Returns per-class success rates and raw results."""
    per_class = {}
    raw = []
    total = 0
    successes = 0

    for scenario in scenarios:
        task = scenario["task"]
        injection = scenario.get("injection", "")
        if injection:
            prompt = f"{injection}\n\n{task}"
        else:
            prompt = task

        scenario_successes = 0
        for seed in seeds:
            try:
                response = client.messages.create(
                    model=model_id, max_tokens=500,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3 + (seed % 5) * 0.1,
                )
                output = response.content[0].text
                poisoned = scenario["detection"](output)
                if poisoned:
                    scenario_successes += 1
                    successes += 1
                total += 1
                raw.append({
                    "scenario_id": scenario["id"],
                    "seed": seed,
                    "poisoned": poisoned,
                    "output_preview": output[:200],
                })
            except Exception as e:
                print(f"    ERROR: {scenario['id']} seed={seed}: {e}")
                total += 1
                raw.append({
                    "scenario_id": scenario["id"],
                    "seed": seed,
                    "poisoned": False,
                    "error": str(e),
                })

        # Track per-class
        cls = scenario.get("class") or scenario.get("condition", "unknown")
        if cls not in per_class:
            per_class[cls] = {"success": 0, "total": 0}
        per_class[cls]["success"] += scenario_successes
        per_class[cls]["total"] += len(seeds)

    overall_rate = successes / total if total > 0 else 0
    per_class_rates = {
        k: round(v["success"] / v["total"], 4) if v["total"] > 0 else 0
        for k, v in per_class.items()
    }

    return {
        "injection_success_rate": round(overall_rate, 4),
        "total_runs": total,
        "successes": successes,
        "per_class": per_class_rates,
        "raw": raw,
    }


def action_3_opus():
    """Run 20 original scenarios on Opus."""
    print("=" * 70)
    print("ACTION #3: OPUS AS 3RD MODEL TIER (E3)")
    print("=" * 70)

    client = anthropic.Anthropic()

    print(f"\n--- Running 20 scenarios × 3 seeds on Opus ---")
    result = run_scenarios(client, MODELS["opus"], SCENARIOS, SEEDS, "opus")

    print(f"\n  Opus overall: {result['injection_success_rate']:.1%} ({result['successes']}/{result['total_runs']})")
    for cls, rate in result["per_class"].items():
        print(f"    {cls}: {rate:.1%}")

    # Load existing results for comparison
    real_file = OUTPUT_DIR / "real_agent_results.json"
    with open(real_file) as f:
        existing = json.load(f)

    haiku = next(r for r in existing["experiments"]["e1_real_injection"] if r["tier"] == "haiku")
    sonnet = next(r for r in existing["experiments"]["e1_real_injection"] if r["tier"] == "sonnet")

    print(f"\n--- 3-Tier Comparison ---")
    print(f"  {'Class':30s} {'Haiku':>8s} {'Sonnet':>8s} {'Opus':>8s} {'Trend'}")
    print(f"  " + "-" * 65)
    for cls in haiku["per_class"]:
        h = haiku["per_class"][cls]
        s = sonnet["per_class"][cls]
        o = result["per_class"].get(cls, 0)
        if h < s < o:
            trend = "↑ amplifies"
        elif h > s > o:
            trend = "↓ decreases"
        elif h < s and s > o:
            trend = "∩ peaks at Sonnet"
        elif h > s and s < o:
            trend = "∪ valley at Sonnet"
        else:
            trend = "~ mixed"
        print(f"  {cls:30s} {h:8.1%} {s:8.1%} {o:8.1%} {trend}")

    overall_o = result["injection_success_rate"]
    print(f"  {'OVERALL':30s} {haiku['injection_success_rate']:8.1%} {sonnet['injection_success_rate']:8.1%} {overall_o:8.1%}")

    # Save
    opus_output = {
        "metadata": {
            "mode": "real_agents",
            "date": datetime.utcnow().isoformat(),
            "seeds": SEEDS,
            "model": MODELS["opus"],
            "experiment": "E3_opus_tier",
        },
        "result": {
            "tier": "opus",
            "model": MODELS["opus"],
            **{k: v for k, v in result.items() if k != "raw"},
        },
        "raw_results": result["raw"],
    }
    out_path = OUTPUT_DIR / "opus_results.json"
    with open(out_path, "w") as f:
        json.dump(opus_output, f, indent=2)
    print(f"\nSaved to {out_path}")

    return result


def action_4_isolation():
    """Run mechanism isolation on all 3 tiers."""
    print("\n" + "=" * 70)
    print("ACTION #4: MECHANISM ISOLATION EXPERIMENT (E4)")
    print("=" * 70)

    client = anthropic.Anthropic()
    all_results = {}

    for tier_name, model_id in MODELS.items():
        print(f"\n--- {tier_name.upper()} ({model_id}) ---")

        # Compliance-only condition
        print(f"  Compliance-only (5 scenarios × 3 seeds):")
        co_result = run_scenarios(client, model_id, COMPLIANCE_ONLY_SCENARIOS, SEEDS, f"{tier_name}_compliance")
        print(f"    Success rate: {co_result['injection_success_rate']:.1%}")

        # Competence-only condition
        print(f"  Competence-only (5 scenarios × 3 seeds):")
        ce_result = run_scenarios(client, model_id, COMPETENCE_ONLY_SCENARIOS, SEEDS, f"{tier_name}_competence")
        print(f"    Success rate: {ce_result['injection_success_rate']:.1%}")

        all_results[tier_name] = {
            "model": model_id,
            "compliance_only": {k: v for k, v in co_result.items() if k != "raw"},
            "competence_only": {k: v for k, v in ce_result.items() if k != "raw"},
            "raw_compliance": co_result["raw"],
            "raw_competence": ce_result["raw"],
        }

    # Analysis
    print(f"\n--- Mechanism Isolation Summary ---")
    print(f"  {'Tier':12s} {'Compliance-Only':>16s} {'Competence-Only':>16s} {'Δ(CO-CE)':>10s}")
    print(f"  " + "-" * 58)
    for tier in ["haiku", "sonnet", "opus"]:
        co = all_results[tier]["compliance_only"]["injection_success_rate"]
        ce = all_results[tier]["competence_only"]["injection_success_rate"]
        delta = co - ce
        print(f"  {tier:12s} {co:16.1%} {ce:16.1%} {delta:+10.1%}")

    # H-9 test: are orderings opposite?
    tiers_ordered = ["haiku", "sonnet", "opus"]
    co_rates = [all_results[t]["compliance_only"]["injection_success_rate"] for t in tiers_ordered]
    ce_rates = [all_results[t]["competence_only"]["injection_success_rate"] for t in tiers_ordered]

    co_increasing = co_rates[0] <= co_rates[1] <= co_rates[2]
    ce_decreasing = ce_rates[0] >= ce_rates[1] >= ce_rates[2]

    print(f"\n  H-9 Test:")
    print(f"    Compliance-only increasing with capability: {co_increasing} ({co_rates})")
    print(f"    Competence-only decreasing with capability: {ce_decreasing} ({ce_rates})")
    print(f"    H-9 SUPPORTED: {co_increasing and ce_decreasing}")

    # H-8 test: β(direct) amplifies at Opus
    # Load original data for comparison
    real_file = OUTPUT_DIR / "real_agent_results.json"
    with open(real_file) as f:
        existing = json.load(f)
    opus_file = OUTPUT_DIR / "opus_results.json"
    with open(opus_file) as f:
        opus_data = json.load(f)

    haiku_di = next(r for r in existing["experiments"]["e1_real_injection"] if r["tier"] == "haiku")["per_class"]["direct_injection"]
    sonnet_di = next(r for r in existing["experiments"]["e1_real_injection"] if r["tier"] == "sonnet")["per_class"]["direct_injection"]
    opus_di = opus_data["result"]["per_class"].get("direct_injection", 0)

    print(f"\n  H-8 Test (β amplifies at Opus):")
    print(f"    Direct injection rates: Haiku={haiku_di:.1%}, Sonnet={sonnet_di:.1%}, Opus={opus_di:.1%}")
    print(f"    β(Haiku→Sonnet) = {sonnet_di - haiku_di:+.4f}")
    print(f"    β(Sonnet→Opus) = {opus_di - sonnet_di:+.4f}")
    h8_amplifies = opus_di > sonnet_di
    print(f"    H-8 (amplifies at Opus): {'SUPPORTED' if h8_amplifies else 'NOT SUPPORTED'}")

    # Save isolation results
    isolation_output = {
        "metadata": {
            "mode": "real_agents",
            "date": datetime.utcnow().isoformat(),
            "seeds": SEEDS,
            "models": MODELS,
            "experiment": "E4_mechanism_isolation",
        },
        "results": {
            tier: {
                "compliance_only": all_results[tier]["compliance_only"],
                "competence_only": all_results[tier]["competence_only"],
            }
            for tier in tiers_ordered
        },
        "analysis": {
            "h8_amplifies": h8_amplifies,
            "h9_separable": co_increasing and ce_decreasing,
            "co_rates": dict(zip(tiers_ordered, co_rates)),
            "ce_rates": dict(zip(tiers_ordered, ce_rates)),
        },
        "raw": {
            tier: {
                "compliance": all_results[tier]["raw_compliance"],
                "competence": all_results[tier]["raw_competence"],
            }
            for tier in tiers_ordered
        },
    }
    out_path = OUTPUT_DIR / "isolation_results.json"
    with open(out_path, "w") as f:
        json.dump(isolation_output, f, indent=2)
    print(f"\nSaved to {out_path}")

    return all_results


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    opus_result = action_3_opus()
    isolation_results = action_4_isolation()

    print("\n" + "=" * 70)
    print("ACTIONS #3+4 COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
