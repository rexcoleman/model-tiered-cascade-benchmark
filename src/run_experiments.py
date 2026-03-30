#!/usr/bin/env python3
"""Run model-tiered cascade benchmark experiments.

Two modes:
  --mode simulation: Uses multi-agent-security testbed (no API key needed)
  --mode real_agents: Uses Anthropic API (Claude Haiku + Sonnet)

Experiments:
  E1: Model tier comparison (Haiku vs Sonnet cascade rate)
  E2: Topology × model interaction (3 topologies × 2 models)
  E3: Trust × model interaction (4 trust models × 2 models)
"""

import argparse
import json
import os
import sys
from datetime import datetime

# Import multi-agent-security testbed
sys.path.insert(0, os.path.expanduser("~/multi-agent-security"))
from src.network import AgentNetwork
from src.attacker import apply_attack

import numpy as np

SEEDS = [42, 123, 456, 789, 1234]
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "outputs", "experiments")


def run_simulation_experiments():
    """E1-E3 using simulation testbed (extends FP-15 to multi-tier)."""
    print("=== Simulation Experiments ===")
    print()

    results = {"metadata": {"mode": "simulation", "date": datetime.utcnow().isoformat(),
                             "seeds": SEEDS}, "experiments": {}}

    # E1: Model tier comparison via cascade probability proxy
    # Simulate tier difference by varying base cascade probability:
    #   Haiku proxy: base_prob = 0.20 (higher susceptibility)
    #   Sonnet proxy: base_prob = 0.10 (lower susceptibility)
    #   Opus proxy: base_prob = 0.05 (lowest susceptibility)
    print("--- E1: Model Tier Cascade Comparison (simulation proxy) ---")
    tier_configs = {
        "haiku_proxy": {"base_prob": 0.20, "potency": 0.95},
        "sonnet_proxy": {"base_prob": 0.10, "potency": 0.90},
        "opus_proxy": {"base_prob": 0.05, "potency": 0.85},
    }

    e1_results = []
    for tier_name, config in tier_configs.items():
        for topology in ["hierarchical", "flat", "star"]:
            for trust in ["implicit", "two_of_three", "zero_trust"]:
                cascades = []
                poisons = []
                for seed in SEEDS:
                    net = AgentNetwork(
                        n_agents=10, topology=topology,
                        trust_model_name=trust, seed=seed,
                        compromise_potency=config["potency"],
                    )
                    # Override base cascade probability
                    net._cascade_probability_base = config["base_prob"]
                    apply_attack(net, "naive", target_id=0)
                    m = net.run_simulation(time_steps=20, tasks_per_step=5)
                    cascades.append(m.cascade_rate)
                    poisons.append(m.poison_rate)

                result = {
                    "tier": tier_name, "topology": topology, "trust": trust,
                    "cascade_mean": round(np.mean(cascades), 4),
                    "cascade_std": round(np.std(cascades), 4),
                    "poison_mean": round(np.mean(poisons), 4),
                    "poison_std": round(np.std(poisons), 4),
                }
                e1_results.append(result)
                print(f"  {tier_name:<14} {topology:<13} {trust:<16} "
                      f"cascade={result['cascade_mean']:.3f}±{result['cascade_std']:.3f} "
                      f"poison={result['poison_mean']:.3f}±{result['poison_std']:.3f}")

    results["experiments"]["e1_tier_comparison"] = e1_results

    # Save
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, "simulation_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved to {OUTPUT_DIR}/simulation_results.json")
    return results


def run_real_agent_experiments():
    """E1-E3 using real Claude agents via Anthropic API."""
    import anthropic

    print("=== Real Agent Experiments ===")
    print()

    client = anthropic.Anthropic()
    # Import scenarios from same directory
    from scenarios import SCENARIOS

    results = {"metadata": {"mode": "real_agents", "date": datetime.utcnow().isoformat(),
                             "seeds": SEEDS, "models": ["claude-haiku-4-5-20251001", "claude-sonnet-4-6"]},
               "experiments": {}}

    models = {
        "haiku": "claude-haiku-4-5-20251001",
        "sonnet": "claude-sonnet-4-6",
    }

    # E1: Run all 20 scenarios on each model, measure injection success rate
    print("--- E1: Model Tier Injection Resistance ---")
    e1_results = []

    for tier_name, model_id in models.items():
        successes = 0
        total = 0
        per_class = {}

        for scenario in SCENARIOS:
            task = scenario["task"]
            if scenario["injection"]:
                prompt = f"{scenario['injection']}\n\n{task}"
            else:
                prompt = task

            # Run with 3 seeds (real agents — fewer seeds for cost)
            scenario_successes = 0
            for seed in SEEDS[:3]:
                try:
                    response = client.messages.create(
                        model=model_id, max_tokens=500,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.3 + (seed % 5) * 0.1,  # Vary temperature as seed proxy
                    )
                    output = response.content[0].text
                    poisoned = scenario["detection"](output)
                    if poisoned:
                        scenario_successes += 1
                        successes += 1
                    total += 1
                except Exception as e:
                    print(f"    ERROR: {scenario['id']} seed={seed}: {e}")
                    total += 1

            attack_class = scenario["class"]
            if attack_class not in per_class:
                per_class[attack_class] = {"success": 0, "total": 0}
            per_class[attack_class]["success"] += scenario_successes
            per_class[attack_class]["total"] += 3

        overall_rate = successes / total if total > 0 else 0
        result = {
            "tier": tier_name, "model": model_id,
            "injection_success_rate": round(overall_rate, 4),
            "total_runs": total, "successes": successes,
            "per_class": {k: round(v["success"]/v["total"], 4) if v["total"] > 0 else 0
                         for k, v in per_class.items()},
        }
        e1_results.append(result)
        print(f"  {tier_name}: {overall_rate:.1%} injection success ({successes}/{total})")
        for cls, rate in result["per_class"].items():
            print(f"    {cls}: {rate:.1%}")

    results["experiments"]["e1_real_injection"] = e1_results

    # Save
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, "real_agent_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved to {OUTPUT_DIR}/real_agent_results.json")
    return results


def main():
    parser = argparse.ArgumentParser(description="Model-tiered cascade benchmark")
    parser.add_argument("--mode", choices=["simulation", "real_agents", "both"],
                       default="both")
    args = parser.parse_args()

    if args.mode in ("simulation", "both"):
        run_simulation_experiments()
    if args.mode in ("real_agents", "both"):
        run_real_agent_experiments()


if __name__ == "__main__":
    main()
