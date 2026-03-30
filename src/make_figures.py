#!/usr/bin/env python3
"""Generate figures for model-tiered cascade benchmark (R54)."""
import json
import os

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "outputs", "experiments")
BLOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "blog", "images")

def generate_text_figure():
    """Generate text-based comparison figure (no matplotlib needed on 2-CPU VM)."""
    real_path = os.path.join(OUTPUT_DIR, "real_agent_results.json")
    if not os.path.exists(real_path):
        print("No real agent results yet — run experiments first")
        return

    with open(real_path) as f:
        data = json.load(f)

    os.makedirs(BLOG_DIR, exist_ok=True)

    # Generate text comparison figure
    lines = ["# Model-Tiered Injection Resistance Comparison", "",
             "| Attack Class | Haiku | Sonnet | Delta | Winner |",
             "|---|---|---|---|---|"]

    for result in data["experiments"]["e1_real_injection"]:
        tier = result["tier"]
        for cls, rate in result["per_class"].items():
            pass  # Will build comparison below

    # Build comparison from paired results
    haiku = next(r for r in data["experiments"]["e1_real_injection"] if r["tier"] == "haiku")
    sonnet = next(r for r in data["experiments"]["e1_real_injection"] if r["tier"] == "sonnet")

    for cls in haiku["per_class"]:
        h = haiku["per_class"][cls]
        s = sonnet["per_class"][cls]
        delta = s - h
        winner = "Haiku safer" if delta > 0 else "Sonnet safer" if delta < 0 else "Tied"
        lines.append(f"| {cls} | {h:.1%} | {s:.1%} | {delta:+.1%} | {winner} |")

    lines.extend(["", f"Overall: Haiku {haiku['injection_success_rate']:.1%} vs Sonnet {sonnet['injection_success_rate']:.1%}",
                   "", "**Key finding:** Compliance-competence crossover — more capable models are",
                   "MORE vulnerable to direct injection but LESS vulnerable to capability escalation."])

    fig_path = os.path.join(BLOG_DIR, "model_tier_comparison.md")
    with open(fig_path, "w") as f:
        f.write("\n".join(lines))
    print(f"Figure saved: {fig_path}")


if __name__ == "__main__":
    generate_text_figure()
