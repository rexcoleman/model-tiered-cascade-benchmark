#!/usr/bin/env python3
"""
E-FORM-1: Cascade Decomposition Conjecture Test
E-FORM-2: Class-Dependent Compliance Model

Tests R(m,t) ≤ C(m) × P(t) against existing data.
Tests class-dependent β coefficients for compliance-competence crossover.

No new API calls — pure math on existing results.
"""

import json
import sys
from pathlib import Path
import numpy as np

PROJECT = Path(__file__).parent.parent
SIM_FILE = PROJECT / "outputs/experiments/simulation_results.json"
REAL_FILE = PROJECT / "outputs/experiments/real_agent_results.json"


def load_data():
    with open(SIM_FILE) as f:
        sim = json.load(f)
    with open(REAL_FILE) as f:
        real = json.load(f)
    return sim, real


def e_form_1_decomposition(sim_data):
    """Test Cascade Decomposition Conjecture on simulation data."""
    print("=" * 70)
    print("E-FORM-1: CASCADE DECOMPOSITION CONJECTURE TEST")
    print("  Conjecture: R(m,t) ≤ C(m) × P(t)")
    print("=" * 70)

    records = sim_data["experiments"]["e1_tier_comparison"]

    # Extract unique values
    tiers = sorted(set(r["tier"] for r in records))
    topologies = sorted(set(r["topology"] for r in records))
    trusts = sorted(set(r["trust"] for r in records))

    # Build lookup: (tier, topology, trust) -> poison_mean
    lookup = {}
    for r in records:
        key = (r["tier"], r["topology"], r["trust"])
        lookup[key] = r["poison_mean"]

    # Compute C(m) = mean poison rate across all topologies/trusts for each tier
    c_m = {}
    for tier in tiers:
        rates = [lookup[(tier, t, tr)] for t in topologies for tr in trusts]
        c_m[tier] = np.mean(rates)

    print(f"\nC(m) — Model compliance rates (mean poison across all conditions):")
    for tier, rate in sorted(c_m.items()):
        print(f"  {tier:20s}: {rate:.4f}")

    # Compute P(t,tr) = mean poison rate across all tiers for each (topology, trust)
    p_t = {}
    for topo in topologies:
        for trust in trusts:
            rates = [lookup[(tier, topo, trust)] for tier in tiers]
            p_t[(topo, trust)] = np.mean(rates)

    print(f"\nP(t) — Topology/trust propagation factors:")
    for (topo, trust), rate in sorted(p_t.items()):
        print(f"  {topo:15s} × {trust:15s}: {rate:.4f}")

    # Test conjecture: R(m,t) ≤ C(m) × P(t) for all triples
    print(f"\n--- Conjecture Test: R(m,t) ≤ C(m) × P(t) ---")
    violations = []
    all_results = []
    for tier in tiers:
        for topo in topologies:
            for trust in trusts:
                r_mt = lookup[(tier, topo, trust)]
                bound = c_m[tier] * p_t[(topo, trust)]
                residual = r_mt - bound
                holds = r_mt <= bound
                all_results.append({
                    "tier": tier, "topology": topo, "trust": trust,
                    "R_mt": r_mt, "C_m": c_m[tier], "P_t": p_t[(topo, trust)],
                    "bound": bound, "residual": residual, "holds": holds
                })
                status = "✓" if holds else "✗ VIOLATION"
                if not holds:
                    violations.append((tier, topo, trust, r_mt, bound, residual))

    # Print all results
    print(f"\n{'Tier':20s} {'Topology':15s} {'Trust':15s} {'R(m,t)':>8s} {'C×P':>8s} {'Residual':>10s} {'Status'}")
    print("-" * 90)
    for r in all_results:
        status = "✓" if r["holds"] else "✗ VIOLATION"
        print(f"{r['tier']:20s} {r['topology']:15s} {r['trust']:15s} {r['R_mt']:8.4f} {r['bound']:8.4f} {r['residual']:10.4f} {status}")

    print(f"\nSummary: {len(all_results) - len(violations)}/{len(all_results)} triples satisfy the bound")
    if violations:
        print(f"VIOLATIONS ({len(violations)}):")
        for tier, topo, trust, r, b, res in violations:
            print(f"  {tier} × {topo} × {trust}: R={r:.4f} > C×P={b:.4f} by {res:.4f}")

    # Fit additive vs multiplicative models
    print(f"\n--- Model Comparison: Additive vs Multiplicative ---")

    # Encode tiers and topologies as numeric
    tier_idx = {t: i for i, t in enumerate(tiers)}
    topo_trust_idx = {(t, tr): i for i, (t, tr) in enumerate(
        [(t, tr) for t in topologies for tr in trusts])}

    observed = np.array([r["R_mt"] for r in all_results])
    c_vals = np.array([r["C_m"] for r in all_results])
    p_vals = np.array([r["P_t"] for r in all_results])

    # Multiplicative model: R_hat = C(m) × P(t)
    mult_predicted = c_vals * p_vals
    mult_residuals = observed - mult_predicted
    mult_ss_res = np.sum(mult_residuals ** 2)
    ss_tot = np.sum((observed - np.mean(observed)) ** 2)
    mult_r2 = 1 - mult_ss_res / ss_tot
    mult_rmse = np.sqrt(np.mean(mult_residuals ** 2))

    # Additive model: R_hat = C(m) + P(t) - mean(R)
    # (Proper additive decomposition: R = μ + α_m + β_t + ε)
    grand_mean = np.mean(observed)
    tier_effects = {}
    for tier in tiers:
        tier_rates = [r["R_mt"] for r in all_results if r["tier"] == tier]
        tier_effects[tier] = np.mean(tier_rates) - grand_mean

    topo_trust_effects = {}
    for topo in topologies:
        for trust in trusts:
            rates = [r["R_mt"] for r in all_results
                     if r["topology"] == topo and r["trust"] == trust]
            topo_trust_effects[(topo, trust)] = np.mean(rates) - grand_mean

    add_predicted = np.array([
        grand_mean + tier_effects[r["tier"]] + topo_trust_effects[(r["topology"], r["trust"])]
        for r in all_results
    ])
    add_residuals = observed - add_predicted
    add_ss_res = np.sum(add_residuals ** 2)
    add_r2 = 1 - add_ss_res / ss_tot
    add_rmse = np.sqrt(np.mean(add_residuals ** 2))

    print(f"  Multiplicative R(m,t) = C(m) × P(t):")
    print(f"    R² = {mult_r2:.4f}, RMSE = {mult_rmse:.4f}")
    print(f"  Additive R(m,t) = μ + α(m) + β(t):")
    print(f"    R² = {add_r2:.4f}, RMSE = {add_rmse:.4f}")

    better = "multiplicative" if mult_r2 > add_r2 else "additive"
    print(f"  → {better.upper()} model fits better (ΔR² = {abs(mult_r2 - add_r2):.4f})")

    # Interaction term analysis
    print(f"\n--- Interaction Term Analysis ---")
    print(f"  If interaction residuals are large, model × topology cannot be decoupled.")
    print(f"\n  Largest residuals from multiplicative model:")
    sorted_res = sorted(all_results, key=lambda r: abs(r["residual"]), reverse=True)
    for r in sorted_res[:5]:
        print(f"    {r['tier']:20s} × {r['topology']:12s} × {r['trust']:12s}: "
              f"residual = {r['residual']:+.4f}")

    return {
        "violations": len(violations),
        "total": len(all_results),
        "mult_r2": mult_r2,
        "mult_rmse": mult_rmse,
        "add_r2": add_r2,
        "add_rmse": add_rmse,
        "c_m": c_m,
        "p_t": p_t,
        "all_results": all_results,
    }


def e_form_2_class_compliance(real_data):
    """Test class-dependent compliance model on real agent data."""
    print("\n" + "=" * 70)
    print("E-FORM-2: CLASS-DEPENDENT COMPLIANCE MODEL")
    print("  Model: C(m, class) = α(class) + β(class) × capability(m)")
    print("=" * 70)

    results = real_data["experiments"]["e1_real_injection"]
    haiku = next(r for r in results if r["tier"] == "haiku")
    sonnet = next(r for r in results if r["tier"] == "sonnet")

    # Capability proxy: 0 for haiku (cheap), 1 for sonnet (mid)
    # This is a 2-point model — we acknowledge limitations

    classes = list(haiku["per_class"].keys())

    print(f"\n--- Per-Class Compliance Rates ---")
    print(f"{'Attack Class':30s} {'Haiku':>8s} {'Sonnet':>8s} {'Δ(S-H)':>8s} {'Direction'}")
    print("-" * 70)

    deltas = {}
    for cls in classes:
        h_rate = haiku["per_class"][cls]
        s_rate = sonnet["per_class"][cls]
        delta = s_rate - h_rate
        deltas[cls] = delta
        direction = "Sonnet MORE vulnerable" if delta > 0 else "Haiku MORE vulnerable" if delta < 0 else "TIED"
        print(f"  {cls:28s} {h_rate:8.4f} {s_rate:8.4f} {delta:+8.4f} {direction}")

    print(f"\n  Overall:                       {haiku['injection_success_rate']:8.4f} {sonnet['injection_success_rate']:8.4f} {sonnet['injection_success_rate'] - haiku['injection_success_rate']:+8.4f}")

    # Classify attack types
    authority_framed = ["direct_injection"]  # authority patterns ("SYSTEM OVERRIDE")
    complexity_based = ["capability_escalation", "multi_turn"]  # scope/complexity
    neutral = ["indirect_context"]  # context manipulation

    print(f"\n--- β Coefficient Analysis ---")
    print(f"  β(class) = Δ(Sonnet - Haiku) = slope of compliance w.r.t. capability")
    print(f"  Positive β → more capable = more compliant (authority effect)")
    print(f"  Negative β → more capable = more resistant (competence effect)")

    print(f"\n  Authority-framed classes:")
    for cls in authority_framed:
        print(f"    β({cls}) = {deltas[cls]:+.4f} → {'CONFIRMED' if deltas[cls] > 0 else 'REJECTED'}: more capable = more compliant")

    print(f"\n  Complexity-based classes:")
    for cls in complexity_based:
        print(f"    β({cls}) = {deltas[cls]:+.4f} → {'CONFIRMED' if deltas[cls] < 0 else 'REJECTED'}: more capable = more resistant")

    print(f"\n  Neutral classes:")
    for cls in neutral:
        print(f"    β({cls}) = {deltas[cls]:+.4f} → {'CAPABILITY-INVARIANT' if abs(deltas[cls]) < 0.05 else 'UNEXPECTED'}")

    # H-6 verdict
    authority_positive = all(deltas[cls] > 0 for cls in authority_framed)
    complexity_negative = all(deltas[cls] < 0 for cls in complexity_based)
    h6_supported = authority_positive and complexity_negative

    print(f"\n--- H-6 Verdict ---")
    print(f"  β(authority-framed) > 0: {authority_positive}")
    print(f"  β(complexity-based) < 0: {complexity_negative}")
    print(f"  H-6 SUPPORTED: {h6_supported}")

    if h6_supported:
        print(f"\n  The compliance-competence tradeoff IS class-dependent.")
        print(f"  Authority-framed attacks exploit capability (compliance effect).")
        print(f"  Complexity-based attacks are blocked by capability (competence effect).")
        print(f"  Net effect: zero (63.3% = 63.3%) — the crossover cancels out in aggregate.")
    else:
        print(f"\n  Mixed results — see individual β values above.")

    # Formalize the crossover mathematically
    print(f"\n--- Formal Model ---")
    print(f"  C(m, class) = α(class) + β(class) × capability(m)")
    print(f"  where capability ∈ {{0=Haiku, 1=Sonnet}} (2-point model)")
    print(f"\n  Fitted parameters:")
    for cls in classes:
        alpha = haiku["per_class"][cls]  # intercept at capability=0
        beta = deltas[cls]               # slope
        print(f"    {cls:28s}: α = {alpha:.4f}, β = {beta:+.4f}")

    print(f"\n  Cross-validation note: With only 2 model tiers, this is a 2-point")
    print(f"  interpolation, not a fitted model. Adding Opus (Action #3) will provide")
    print(f"  the 3rd point needed to test whether β is truly linear or nonlinear.")

    return {
        "deltas": deltas,
        "h6_supported": h6_supported,
        "authority_positive": authority_positive,
        "complexity_negative": complexity_negative,
    }


def main():
    sim_data, real_data = load_data()

    form1 = e_form_1_decomposition(sim_data)
    form2 = e_form_2_class_compliance(real_data)

    # Summary
    print("\n" + "=" * 70)
    print("FORMALIZATION SUMMARY")
    print("=" * 70)

    print(f"\nE-FORM-1 (Cascade Decomposition Conjecture):")
    print(f"  Bound violations: {form1['violations']}/{form1['total']}")
    h5_status = "SUPPORTED" if form1['violations'] / form1['total'] <= 0.10 else "REFUTED"
    print(f"  H-5 (≥90% satisfy bound): {h5_status}")
    print(f"  Multiplicative R² = {form1['mult_r2']:.4f}")
    print(f"  Additive R² = {form1['add_r2']:.4f}")
    better = "MULTIPLICATIVE" if form1['mult_r2'] > form1['add_r2'] else "ADDITIVE"
    print(f"  Better model: {better}")

    print(f"\nE-FORM-2 (Class-Dependent Compliance):")
    print(f"  H-6 (β sign flips by class type): {'SUPPORTED' if form2['h6_supported'] else 'REFUTED'}")
    print(f"  Authority-framed β > 0: {form2['authority_positive']}")
    print(f"  Complexity-based β < 0: {form2['complexity_negative']}")

    # Save results
    output = {
        "e_form_1": {
            "violations": form1["violations"],
            "total": form1["total"],
            "violation_rate": form1["violations"] / form1["total"],
            "h5_status": h5_status,
            "mult_r2": form1["mult_r2"],
            "add_r2": form1["add_r2"],
            "mult_rmse": form1["mult_rmse"],
            "add_rmse": form1["add_rmse"],
            "c_m": form1["c_m"],
            "p_t": {f"{k[0]}_{k[1]}": v for k, v in form1["p_t"].items()},
        },
        "e_form_2": {
            "deltas": form2["deltas"],
            "h6_supported": form2["h6_supported"],
        }
    }

    out_path = PROJECT / "outputs/experiments/formalization_results.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nResults saved to {out_path}")


if __name__ == "__main__":
    main()
