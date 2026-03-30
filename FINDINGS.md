---
project: "Model-Tiered Agent Cascade Benchmark"
fp: "SE-147-cascade"
status: IN_PROGRESS
quality_score: null
last_scored: null
profile: security-ml
---

# Model-Tiered Agent Cascade Benchmark

> **Status:** IN_PROGRESS — experiments not yet run
> **Project:** SE-147-cascade (Model-Tiered Agent Cascade Benchmark)

---

## Claim Strength Legend

| Tag | Meaning |
|-----|---------|
| [DEMONSTRATED] | Directly measured, ≥3 seeds, CI reported |
| [SUGGESTED] | Consistent pattern, limited conditions |
| [PROJECTED] | Extrapolated from partial evidence |
| [HYPOTHESIZED] | Untested prediction |

---

## Key Results

*Pending experiment execution.*

---

## Hypothesis Resolutions

| ID | Prediction | Result | Verdict |
|----|-----------|--------|---------|
| H-1 | Haiku cascades faster than Sonnet by ≥10pp | PENDING | PENDING |
| H-2 | Topology ranking differs by model tier | PENDING | PENDING |
| H-3 | Zero-trust helps Haiku more than Sonnet | PENDING | PENDING |
| H-4 | Security valley at mid-tier | PENDING | PENDING |

---

## Negative / Unexpected Results

*Pending experiment execution.*

---

## Related Work

### Multi-Agent Cascade Security

**Coleman FP-15 (2026)** established cascade propagation rates under 3 trust models and 3 topologies using Claude Haiku only. Key finding: topology × trust interaction (H-9 refutation). This work extends FP-15 by adding model tier as an independent variable — testing whether topology × trust interaction holds across model capability levels.

**Cohen et al. (2024)** demonstrated self-replicating adversarial inputs across agents. Single model tier. We quantify propagation rate BY model tier.

**Gu et al. (2024)** showed one image can jailbreak millions of multimodal agents via shared input channel. Different propagation mechanism (shared input vs delegation cascade). We test delegation-based cascade per tier.

**Steinberger (2025)** warned qualitatively: "Don't use cheap models — very gullible." We quantify exactly how much more gullible, with controlled experiments.

**Tian et al. (2024)** evaluated LLM agent safety in multi-agent chat. Focus on conversational safety; we focus on task-delegation cascade where the risk is poisoned decisions, not harmful text.

### Information Theory Connection

**Shannon (1948)** defined channel capacity — the maximum rate of reliable information transmission through a noisy channel. We frame agent delegation as a noisy channel where model capability determines bandwidth: higher-capability models transmit more information per delegation step, which could mean more poisoned information per cascade hop.

### Capability-Based Security

**Saltzer & Schroeder (1975)** established the principle of least authority in computer systems. Our two-of-three constraint (from FP-15 E7) imports this principle to multi-agent systems. This work tests whether the principle's effectiveness depends on model capability tier.

---

## Limitations

*Pending experiment execution. Known limitations from design:*
- Only Anthropic models (Claude Haiku vs Sonnet) — not generalizable to OpenAI/open-source without further testing
- 20 scenarios may not cover full attack surface
- Real agent experiments use temperature variation as seed proxy, not true random seeds
- "Cascade rate" measures compromise, not damage severity

---

## Novelty Assessment

> Target: 7/10.

**Prior art search:** arXiv cs.CR + cs.AI for "model tier cascade", "LLM model comparison agent security", "agent cascade model capability" 2024-2026. 7 papers reviewed (see Related Work). 0 papers test model-tier effect on cascade propagation.
**Papers differentiated:** Coleman FP-15 (single tier), Cohen 2024 (single tier), Gu 2024 (shared input not delegation), Steinberger 2025 (qualitative not quantified), Tian 2024 (chat safety not cascade).
**Contribution type:** Novel combination — applying cascade methodology across model tiers.
**What surprised us:** *Pending experiments.*

**Formal contribution** (conjecture):
> CASCADE DECOMPOSITION CONJECTURE: Cascade propagation rate R(m,t) ≤ C(m) × P(t) where C(m) is model-specific compliance rate and P(t) is topology-dependent propagation factor. If this multiplicative decomposition holds, practitioners can independently optimize model choice and topology choice. If it DOESN'T hold (interaction term is significant), the optimization is coupled and practitioners must consider model × topology jointly.

---

## Practitioner Impact

> Target: 7/10.

**Problem magnitude:** 100K+ developers using multi-agent frameworks must choose LLM tier without security data. Every deployment decides "Haiku for cost or Sonnet for quality" without knowing cascade implications.

**Actionable recommendations:** *Pending experiments — will provide model selection guidance per topology.*

**Artifacts released:**

| Artifact | Install Method | Status |
|----------|---------------|--------|
| 20-scenario benchmark dataset | GitHub JSON | PLANNED → SHIPPED with experiments |
| reproduce.sh | bash reproduce.sh | SHIPPED |
| Comparison table | Copy from FINDINGS | PLANNED |

**Real-world validation:** Real Claude agents (Haiku + Sonnet) via Anthropic API. Not simulation.

---

## Cross-Domain Connections

**Domains connected:** Information theory (noisy channel), capability-based security (Saltzer & Schroeder 1975), multi-agent LLM security.

**Methods imported:** Shannon's noisy channel framing — model capability as channel bandwidth affecting error rate per delegation step. If cascade rate tracks with model capacity in a predictable way, information-theoretic bounds apply.

**Principle generalization:** Controllability principle (FP-01/05/12/15) — model capability affects attacker controllability of the delegation channel. Validated in:
- Domain 1: ML feature controllability (FP-01, FP-05)
- Domain 2: RL observation controllability (FP-12)
- Domain 3: Multi-agent delegation controllability (FP-15)
- Domain 4: Model-tier delegation controllability (this work — tests whether capability tier changes controllability)

| Domain | Connection | Transfer Evidence |
|--------|-----------|-------------------|
| Information theory | Delegation as noisy channel, model as bandwidth | Pending — will test if cascade rate ∝ model capacity |
| Controllability (FP-01/05/12/15) | Model tier affects attacker controllability | Pending — extends controllability principle to 4th domain |

---

## Generalization Analysis

> Target: 6/10.

**Scope:** Claude Haiku (cheap tier) and Claude Sonnet (mid tier) via Anthropic API. 20 scenarios × 3 seeds per model. Simulation proxy using multi-agent-security testbed for 3 tier proxies.

**Evaluation conditions:**

| Condition | Result | vs Primary Setting |
|-----------|--------|-------------------|
| Claude Haiku (real agent) | PENDING | Primary condition 1 |
| Claude Sonnet (real agent) | PENDING | Primary condition 2 |
| Simulation proxy (3 tiers) | PENDING | Sim-to-real comparison per tier |

**Failure modes:** Pre-registered in EXPERIMENTAL_DESIGN.md §8c.

**Transfer assessment:** Framework is model-agnostic. Others can run `reproduce.sh` with different API keys to extend to GPT-4o, Llama, etc.

---

## Primary Contribution (ONE statement)

> Model tier and network topology interact non-additively in determining multi-agent cascade vulnerability — the first empirical measurement of this interaction, providing practitioners with data to jointly optimize model selection and network architecture for security.

**Supporting experiments:** E1 (tier comparison), E2 (topology × model interaction), E3 (trust × model interaction).

---

## Breakthrough Question

> Is there a "security valley" — a model capability level where cascade resistance is WORSE than both cheaper and more expensive models? If mid-tier models are smart enough to follow poisoned instructions but not smart enough to detect them, the cost-security tradeoff is non-monotonic, and the cheapest safe option might not be the cheapest model.

---

## Content Hooks

| Finding | Blog Hook | Audience |
|---------|-----------|----------|
| Model tier cascade rates | "Your cheap AI agents are X% more vulnerable than you think" | Agent builders |
| Topology × model interaction | "Why upgrading your model isn't enough — topology matters too" | System architects |
| Security valley | "The most dangerous AI model tier isn't the cheapest" | CISOs, MLOps |

---

## Artifact Registry

| Artifact | Path | Type |
|----------|------|------|
| Simulation results | outputs/experiments/simulation_results.json | JSON |
| Real agent results | outputs/experiments/real_agent_results.json | JSON |
| 20 injection scenarios | src/scenarios.py | Python |
| Reproduction script | reproduce.sh | Bash |
