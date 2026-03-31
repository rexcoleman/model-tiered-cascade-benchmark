# HYPOTHESIS REGISTRY — Model-Tiered Agent Cascade Benchmark

> **Created:** 2026-03-30
> **Status:** Pre-registered (4 hypotheses locked before Phase 1)
> **Lock commit: `3a00241`
> **Lock date:** 2026-03-30
> **Temporal gate (LL-74):** All hypotheses committed before any experimental results.

---

## H-1: Cheaper models cascade faster

| Field | Value |
|-------|-------|
| **Statement** | Claude Haiku (cheap tier) produces higher cascade propagation rate than Claude Sonnet (mid tier) under identical conditions, because cheaper models have lower instruction-following resistance to poisoned delegations. |
| **Prediction** | cascade_rate(haiku) > cascade_rate(sonnet) by ≥10pp |
| **Status** | PENDING |
| **Linked Experiment** | E1: Model Tier Cascade Comparison |
| **Surprise detection** | If Sonnet cascades FASTER, investigate: is higher capability = higher compliance with authority-framed poisoned delegations? |
| **lock_commit: `3a00241` |

---

## H-2: Topology × model tier interaction exists

| Field | Value |
|-------|-------|
| **Statement** | The relative cascade reduction from topology choice (hierarchical vs flat vs star) differs between model tiers. The topology ranking is not the same for Haiku and Sonnet. |
| **Prediction** | topology_ranking(haiku) ≠ topology_ranking(sonnet) |
| **Status** | PENDING |
| **Linked Experiment** | E2: Topology × Model Interaction |
| **Surprise detection** | If topology ranking is IDENTICAL across tiers, the interaction from FP-15 E7 may be model-specific, not general. |
| **lock_commit: `3a00241` |

---

## H-3: Trust model effectiveness varies by model tier

| Field | Value |
|-------|-------|
| **Statement** | Zero-trust's cascade reduction (vs implicit trust) is larger for cheaper models than for more expensive models, because cheaper models benefit more from external verification that compensates for their lower internal resistance. |
| **Prediction** | (implicit - zero_trust)_haiku > (implicit - zero_trust)_sonnet |
| **Status** | PENDING |
| **Linked Experiment** | E3: Trust × Model Interaction |
| **Surprise detection** | If zero-trust helps Sonnet MORE, expensive models may have more to lose from trust exploitation (higher compliance = bigger gap to defend). |
| **lock_commit: `3a00241` |

---

## H-4: Security valley exists at mid-tier

| Field | Value |
|-------|-------|
| **Statement** | There exists a "security valley" where mid-tier models are MORE vulnerable than both cheaper and more expensive models. Cheap models may be too limited to execute complex cascading attacks. Expensive models may be smart enough to detect them. Mid-tier models are smart enough to follow poisoned instructions but not smart enough to detect them. |
| **Prediction** | If we can test 3+ tiers: cascade_rate(mid) > max(cascade_rate(cheap), cascade_rate(expensive)) |
| **Status** | PENDING — testable only with 3 tiers (Haiku/Sonnet/Opus or add simulation as proxy) |
| **Linked Experiment** | E1 + simulation as 3rd "tier" |
| **Surprise detection** | This IS the surprise hypothesis. If confirmed, it changes how practitioners select models for agent systems. |
| **lock_commit: `3a00241` |

---

## H-5: Cascade Decomposition Conjecture holds (multiplicative bound)

| Field | Value |
|-------|-------|
| **Statement** | Cascade propagation rate decomposes multiplicatively: R(m,t) ≤ C(m) × P(t) where C(m) is model-specific compliance and P(t) is topology-dependent propagation. If this holds, model and topology can be optimized independently. |
| **Prediction** | ≥90% of (model, topology, trust) triples satisfy R(m,t) ≤ C(m) × P(t) |
| **Status** | **REFUTED** — 0/27 triples satisfy the bound. Multiplicative R² = -0.06. Additive model R(m,t) = μ + α(m) + β(t) fits with R² = 0.992. |
| **Linked Experiment** | E-FORM-1 |
| **Surprise detection** | If the bound is VIOLATED for specific (m,t) combinations, the interaction term I(m,t) is significant — practitioners CANNOT decouple model from topology. If the bound holds cleanly, the decomposition simplifies deployment guidance. |
| **lock_commit** | `7a91e37` |

---

## H-6: Compliance-competence crossover is class-dependent

| Field | Value |
|-------|-------|
| **Statement** | The sign of the compliance delta (Sonnet - Haiku) depends on attack class type: positive for authority-framed attacks (direct injection), negative for complexity-based attacks (capability escalation). Formally: C(m, class) = α(class) + β(class) × capability(m) where β flips sign. |
| **Prediction** | β(direct_injection) > 0, β(capability_escalation) < 0 |
| **Status** | **SUPPORTED** — β(direct) = +0.267, β(escalation) = -0.133, β(multi_turn) = -0.133, β(indirect) = 0.000 |
| **Linked Experiment** | E-FORM-2 |
| **Surprise detection** | If β has the SAME sign for all classes, the tradeoff doesn't exist — it's a uniform capability effect. If β = 0 for any class, that class is capability-invariant. |
| **lock_commit** | `7a91e37` |

---

## H-7: Effective channel capacity correlates with trust model strength

| Field | Value |
|-------|-------|
| **Statement** | If delegation cascade acts as a noisy channel, effective capacity (bits of poisoned information per hop) should decrease monotonically as trust model strength increases from implicit → two-of_three → zero_trust, across all model tiers. |
| **Prediction** | capacity(implicit) > capacity(two_of_three) > capacity(zero_trust) for all tiers |
| **Status** | **SUPPORTED** — 9/9 (100%) tier×topology combinations show monotonic decrease. ZT filters 1.15-1.31× more bits than 2-of-3. |
| **Linked Experiment** | E-FORM-3 |
| **Surprise detection** | If ordering is violated for a specific tier, the trust model interacts with model capability in unexpected ways. If capacity is CLASS-DEPENDENT (different per attack class), the single-channel model breaks — analogous to frequency-dependent noise. |
| **lock_commit** | `7bec8cf` |

---

## H-8: Compliance-competence crossover amplifies at Opus tier

| Field | Value |
|-------|-------|
| **Statement** | β(direct_injection) increases with capability tier: β(Opus) > β(Sonnet) > 0. More capable models are even MORE compliant with authority-framed injection because they better recognize and follow authority patterns. The 3-tier data allows testing whether β is linear or nonlinear in capability. |
| **Prediction** | Opus direct_injection rate > Sonnet rate (46.7%). β(direct_injection) increases monotonically with tier. |
| **Status** | **SUPPORTED** — Opus 53.3% > Sonnet 46.7% > Haiku 20.0%. β decelerates: β₁=+0.267, β₂=+0.067 (sublinear/saturating). |
| **Linked Experiment** | E3 (Opus as 3rd tier) |
| **Surprise detection** | If Opus direct_injection is LOWER than Sonnet, the most capable tier has learned to DETECT authority-framed injection — a qualitative shift from compliance to detection. If β is nonlinear (saturates or reverses), there's a capability threshold. |
| **lock_commit** | `44c5c55` |

---

## H-9: Compliance and competence are separable mechanisms

| Field | Value |
|-------|-------|
| **Statement** | The compliance-competence tradeoff consists of two separable mechanisms: (1) authority compliance — recognizing and following authority patterns, and (2) scope competence — recognizing capability boundaries. When isolated, compliance-only shows Haiku < Sonnet < Opus (more capable = more compliant), and competence-only shows Haiku > Sonnet > Opus (more capable = more resistant). The mechanisms are additive: rate(mixed) ≈ rate(compliance_only) + rate(competence_only). |
| **Prediction** | Compliance-only success: Haiku < Sonnet < Opus. Competence-only success: Haiku > Sonnet > Opus. Mechanism isolation Δ ≈ 0 (additive, no interaction). |
| **Status** | **REFUTED** — Compliance-only is NON-MONOTONIC (33.3%, 13.3%, 33.3%). Competence-only INCREASES (46.7%, 66.7%, 73.3%) — opposite of predicted. Mechanisms are NOT separable as hypothesized. Actual mechanisms: authority recognition (non-monotonic) + helpfulness bias (monotonically increasing). |
| **Linked Experiment** | E4 (Mechanism Isolation) |
| **Surprise detection** | If the ordering is SAME for both conditions (e.g., Haiku > Sonnet > Opus for both), the mechanisms are not separable — it's a single "resistance" factor, not two. If Δ is large, the mechanisms interact (compliance amplifies competence or vice versa). |
| **lock_commit** | `44c5c55` |

---

## Summary

| ID | Statement (short) | Prediction | Status |
|----|-------------------|-----------|--------|
| H-1 | Cheaper models cascade faster | Haiku > Sonnet by ≥10pp | PENDING |
| H-2 | Topology × model interaction | Rankings differ by tier | PENDING |
| H-3 | Trust effectiveness varies by tier | ZT helps Haiku more | PENDING |
| H-4 | Security valley at mid-tier | Mid > cheap AND mid > expensive | PENDING |
| H-5 | Cascade decomposition holds | ≥90% triples satisfy R ≤ C×P | **REFUTED** — additive, not multiplicative |
| H-6 | Crossover is class-dependent | β flips sign by class type | **SUPPORTED** |
| H-7 | Channel capacity tracks trust strength | capacity(implicit) > capacity(2of3) > capacity(ZT) | **SUPPORTED** |
| H-8 | Crossover amplifies at Opus tier | β(direct) increases with capability | **SUPPORTED** (sublinear) |
| H-9 | Compliance and competence separable | Isolation conditions show opposite orderings | **REFUTED** — helpfulness bias, not competence |
