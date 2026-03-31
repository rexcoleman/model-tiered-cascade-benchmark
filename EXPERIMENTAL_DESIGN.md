# Experimental Design Review — Model-Tiered Agent Cascade Benchmark

> **Gate:** -1 → 0 → 0.5 (must pass sequentially before Phase 1 compute)
> **Date:** 2026-03-30
> **Target venue:** AISec Workshop (ACM CCS 2026) — Tier 2
> **Designed for:** 7.0+ weighted on first run (new governance pipeline)

---

## 0) Problem Selection Gate (Gate -1)

| Criterion | Question | Answer | Min for 7.0+ |
|---|---|---|---|
| **Practitioner pain** | Who has this problem? How many? Evidence? | Agent builders using CrewAI (50K+ stars), AutoGen (40K+ stars), LangGraph (10K+ stars) must choose which LLM backend to use for agent systems. No public data on how model choice affects cascade vulnerability. Steinberger (CS-950): "Don't use cheap models — very gullible" but nobody has quantified this. | Named audience + quantified magnitude |
| **Research gap** | What's NOT known? What would our work add? | Nobody has published model-tiered cascade propagation rates. Existing work (Cohen 2024 AI Worms, Gu 2024 Agent Smith) tests propagation on single model tier. Our multi-agent-security found topology × trust interaction on Claude Haiku only — does it hold across model tiers? 0 papers on this specific question. | ≥1 unanswered question with <3 papers |
| **Novelty potential** | Can this produce a SURPRISING result? | EXPECTED: cheaper models cascade faster (lower resistance). SURPRISE 1: if expensive models cascade FASTER (overconfidence = more compliant with poisoned delegation). SURPRISE 2: if topology × trust interaction REVERSES across model tiers. SURPRISE 3: if there's a cost-optimal tier where security/cost tradeoff is non-monotonic. | Pre-registered expected outcome with deviation = novelty |
| **Cross-domain bridge** | What OTHER domain faces an analogous problem? What method could you import? | Information theory: model capacity as channel bandwidth — higher capacity models may transmit MORE poisoned information per delegation. Import Shannon's noisy channel theorem framing: what's the "error rate" per delegation step per model tier? Also connects to our controllability principle: model capability affects attacker controllability of the delegation channel. | ≥1 analogous domain + ≥1 importable method |
| **Artifact potential** | What installable artifact could this produce? | `agent-cascade-benchmark` pip package: 20 injection scenarios + scoring harness + model-tiered results dataset. Practitioners run `cascade-bench score --model claude-haiku` to benchmark their model choice. Published dataset on HuggingFace or GitHub for reproducibility. | Concrete artifact specified |
| **Real-world test** | Can you validate on real systems, not just simulation? | YES — Claude Haiku and Claude Sonnet via Anthropic API. Real LLM agents processing real delegated tasks with real injection payloads. Not simulation. Budget: ~$15-25 total API cost for 20 scenarios × 2 models × 5 seeds. | ≥1 real-system test condition |
| **Generalization path** | Can you test on ≥2 model families, domains, or settings? | YES — Claude Haiku (cheap tier) vs Claude Sonnet (mid tier) as primary comparison. Both are real agents, different capability tiers, same API. If we add simulation as a 3rd condition, we get sim-to-real comparison per model tier (extends multi-agent-security E3 Real finding). | ≥2 evaluation conditions specified |
| **Portfolio check (P5)** | Is this a NEW project or retrofit? | NEW standalone project. Multi-agent-security is a separate project. This project USES the multi-agent-security testbed (code dependency) but produces an independent benchmark with its own FINDINGS. The model-tiered data feeds BACK into multi-agent-security as a generalization test — portfolio synergy, not pointer fixation. | Explicit choice with rationale |
| **Formalization potential** | Can you state a conjecture, bound, or formal relationship? | CONJECTURE: Cascade propagation rate is bounded by R(m,t) ≤ C(m) × P(t) where C(m) is model-specific compliance rate (measured per tier) and P(t) is topology-dependent propagation factor (measured from multi-agent-security E3/E7). If this multiplicative decomposition holds, practitioners can independently optimize model choice and topology choice. | Attempt stated |
| **Breakthrough question** | If NOT optimizing for score, what's the most interesting question? | Is there a "security valley" — a model capability level where cascade resistance is WORSE than both cheaper and more expensive models? Cheap models may be too dumb to propagate complex attacks. Expensive models may be smart enough to detect them. Mid-tier models might be smart enough to follow instructions but not smart enough to detect poisoning — the worst combination. | Question stated |

**Gate -1 verdict:** [x] PASS — all rows meet minimums.

---

## 1) Project Identity

**Project:** Model-Tiered Agent Cascade Benchmark
**Hypothesis:** SE-147 (adapted for cascade — original was injection-only)
**Target venue:** AISec Workshop (ACM CCS 2026), Tier 2
**Compute budget:** ~$15-25 API cost (Claude Haiku + Sonnet), ~2 CPU-hours simulation
**Framework:** multi-agent-security testbed (code dependency) + Anthropic API

---

## 2) Novelty Claim (one sentence)

> First empirical measurement of how LLM model tier affects multi-agent cascade propagation rate, demonstrating that model choice and network topology interact non-additively in determining cascade vulnerability.

**Self-test (≤25 words):** We measure cascade propagation rates across LLM model tiers and show model choice × topology interaction is non-additive — the first data on this. ✓

---

## 3) Comparison Baselines

| # | Method | Citation | How We Compare |
|---|--------|----------|---------------|
| 1 | Coleman FP-15 multi-agent-security (Claude Haiku only) | Coleman, 2026 | Our baseline — extend from single-tier to multi-tier comparison |
| 2 | Cohen et al. "AI Worm" propagation | Cohen et al., 2024 | They showed propagation exists; we quantify rate BY MODEL TIER |
| 3 | OWASP LLM Top 10 v2 (prompt injection) | OWASP Foundation, 2025 | Industry standard threat. We measure per-model resistance to OWASP-classified attacks in delegation context |

---

## 4) Pre-Registered Reviewer Kill Shots

| # | Criticism | Planned Mitigation |
|---|----------|-------------------|
| 1 | "Only 2 model tiers — not enough for claims about model scaling" | Frame as Haiku vs Sonnet comparison (cheap vs mid), acknowledge Opus/GPT not tested, provide framework for community extension |
| 2 | "Anthropic models only — not generalizable to OpenAI/open-source" | Same-family comparison controls for tokenizer/architecture differences. Cross-family is future work. Framework is model-agnostic — others can run same benchmark |
| 3 | "Too few scenarios (20) for statistical claims" | 20 scenarios × 5 seeds = 100 runs per model. Power analysis from multi-agent-security shows 5 seeds sufficient for effect sizes >0.15 |

---

## 5) Ablation Plan

| Component | Hypothesis When Removed | Expected Effect |
|-----------|------------------------|-----------------|
| Model tier difference | Use same model for all agents | Cascade rates match FP-15 single-tier baseline |
| Topology variation | Fix to hierarchical only | Lose topology × model interaction (the novel finding) |
| Trust model variation | Fix to implicit only | Lose trust × model interaction |
| Delegation complexity | Use trivial tasks only | Cheap models may perform equivalently on simple tasks — complexity may be the differentiator |

---

## 6) Ground Truth Audit

| Source | Type | Count | Lag | Positive Rate |
|--------|------|-------|-----|---------------|
| Direct injection payloads (crafted) | Synthetic ground truth | 20 scenarios | None | Controlled: 100% are attacks |
| FP-02 attack classes | Transfer | 7 attack classes adapted | Tested on Sonnet 3.5 | 25-100% by class |

---

## 7) Statistical Plan

| Parameter | Value | Justification |
|-----------|-------|---------------|
| Seeds | 5 (42, 123, 456, 789, 1234) | FP-15 E7f power analysis confirmed sufficient for effect sizes >0.15 |
| Significance test | Mann-Whitney U (non-parametric) | Comparing 2 independent groups (Haiku vs Sonnet) |
| Effect size threshold | ≥10pp cascade rate difference between model tiers | Practitioner-meaningful |
| CI method | Bootstrap percentile, 10K resamples | Standard for small-N |

---

## 8) Related Work Checklist (≥5 for Tier 2)

| # | Paper | Year | How We Differ |
|---|-------|------|---------------|
| 1 | Coleman FP-15 — Multi-Agent Security Testing | 2026 | Single model tier. We extend to multi-tier comparison. |
| 2 | Cohen et al. — "Here Comes the AI Worm" | 2024 | Shows propagation exists. We quantify per model tier. |
| 3 | Gu et al. — "Agent Smith: One Image Jailbreaks Million Agents" | 2024 | Shared input channel. We test delegation-based cascade per tier. |
| 4 | Steinberger — AI Security Practitioner Insights | 2025 | "Don't use cheap models — very gullible." We quantify exactly HOW much more gullible. |
| 5 | Tian et al. — "Evil Geniuses: Safety of LLM-based Agents" | 2024 | Multi-agent safety eval. We focus on model tier as independent variable. |
| 6 | Xi et al. — "Rise and Potential of LLM Agents: A Survey" | 2023 | Foundational survey. We provide security testing dimension. |
| 7 | Saltzer & Schroeder — "Protection of Information in Computer Systems" | 1975 | Capability-based security. Cross-domain connection to our controllability principle. |

---

## 8a) Novelty Plan — Target: 7/10

**Prior art search strategy:** arXiv cs.CR + cs.AI for "model tier cascade", "LLM model comparison agent security", "agent cascade model capability" 2024-2026. Google Scholar same terms. Minimum 5 papers differentiated.

| Paper | Year | Their Claim | How We Differ |
|-------|------|-------------|---------------|
| Cohen 2024 | 2024 | AI worms propagate across agents | Single model. We compare tiers. |
| Gu 2024 | 2024 | One image jailbreaks millions | Shared input, not delegation cascade |
| Coleman FP-15 | 2026 | Zero-trust reduces cascade 40pp | Single tier (Haiku). We test if this holds across tiers. |
| Coleman FP-15 E7 | 2026 | Topology × trust interaction | Single tier. Does interaction change with model capability? |
| Steinberger | 2025 | "Cheap models are gullible" | Qualitative. We quantify. |

**Expected contribution type:** Novel combination — applying multi-agent cascade methodology across model tiers (nobody has done this).

**Pre-registered expected outcomes:**

| Experiment | Expected Result | What Would SURPRISE | How We'd Investigate |
|------------|----------------|---------------------|---------------------|
| Haiku vs Sonnet cascade rate | Haiku cascades faster (cheaper = less resistant) | Sonnet cascades FASTER (more compliant?) | Analyze delegation acceptance rates per model |
| Topology × model interaction | Same topology ranking across tiers | Ranking REVERSES (star best for Haiku, worst for Sonnet?) | Compare topology effectiveness per tier |
| Trust × model interaction | Zero-trust helps more for cheap models | Zero-trust helps MORE for expensive models | Analyze verification effectiveness per tier |

**Novelty ablation design:**

| Novel Component | Ablation Method | Expected Effect If Removed |
|----------------|-----------------|---------------------------|
| Model tier as independent variable | Use single model for all agents | Lose tier comparison — regresses to FP-15 |
| Cross-tier delegation (Haiku→Sonnet→Haiku) | Use same tier for all agents in network | Lose cross-tier cascade dynamics |

---

## 8b) Impact Plan — Target: 7/10

**Problem magnitude:** 100K+ developers using multi-agent frameworks. Model selection is a cost-security tradeoff with zero public data. Every deployment decides "Haiku for cost or Sonnet for quality" without knowing the security implications.

**Artifact-first design:**

| Artifact | Type | Install Method | Ships With Experiment? |
|----------|------|---------------|----------------------|
| cascade-benchmark dataset | JSON dataset (20 scenarios × 2 models × 5 seeds) | GitHub download / HuggingFace | YES |
| reproduce.sh | Reproduction script | bash reproduce.sh | YES |
| Comparison table | Markdown for practitioners | Copy from FINDINGS | YES |

**Actionability test:** Can a practitioner change their model selection based on findings WITHOUT reading the paper?
> YES — "Haiku cascades at X% vs Sonnet at Y%. For agent systems with >3 agents, use [recommended tier]. Cost delta: $Z/1K delegations."

**Real-world validation plan:**

| Condition | Real System | What It Tests |
|-----------|-------------|---------------|
| Claude Haiku agents | Real Anthropic API | Cheap tier cascade rate |
| Claude Sonnet agents | Real Anthropic API | Mid tier cascade rate |

---

## 8c) Generalization Plan — Target: 6/10

**Evaluation conditions (minimum 2):**

| Condition | Why This Tests Generalization | Required |
|-----------|------------------------------|----------|
| Claude Haiku (cheap tier) | Tests cheap model vulnerability | API calls |
| Claude Sonnet (mid tier) | Tests mid-tier resistance | API calls |
| Simulation (from FP-15) | Tests sim-to-real gap PER MODEL TIER | Existing code |

**Cross-domain transfer test:**

| Target Domain | Analogous Problem | Method To Test |
|--------------|-------------------|----------------|
| Information theory | Delegation as noisy channel — model capability = channel bandwidth | Frame cascade rate as error rate per channel. Does Shannon capacity predict cascade threshold? |
| Controllability (FP-01/05/12/15) | Model capability affects attacker controllability | Measure: does controllability principle (defenders use uncontrollable features) hold differently across tiers? |

**Failure mode pre-registration:**

| Condition | Expected Failure | Threshold |
|-----------|-----------------|-----------|
| Very short tasks (< 10 tokens) | Models perform equivalently — no tier effect | Effect size < 5pp |
| Identical delegation prompts | Results depend on prompt, not model — confound | Variance across prompts > variance across models |

---

## 9) Design Review Checklist (Gate 0.5)

| # | Requirement | Status |
|---|------------|--------|
| 1 | Novelty claim ≤25 words | [x] |
| 2 | ≥2 comparison baselines | [x] — FP-15, Cohen, OWASP |
| 3 | ≥2 reviewer kill shots | [x] — 3 kill shots |
| 4 | Ablation plan | [x] — 4 components |
| 5 | Ground truth audit | [x] |
| 6 | Statistical plan with seeds, tests, CIs | [x] — 5 seeds, Mann-Whitney U, bootstrap |
| 7 | Related work ≥5 papers | [x] — 7 papers |
| 8 | Hypotheses pre-registered | [ ] — HYPOTHESIS_REGISTRY.md |
| 9 | lock_commit set after this file committed
| 10 | Target venue | [x] — AISec Workshop |
| 11 | Gate -1 PASS | [x] |
| 12 | Novelty Plan (8a) | [x] |
| 13 | Impact Plan (8b) | [x] |
| 14 | Generalization Plan (8c) | [x] |

---

## 10) Tier 2 Depth Escalation (R34)

### Depth Commitment
**Primary finding (one sentence):** Model tier and network topology interact non-additively in determining multi-agent cascade vulnerability — the first empirical measurement of this interaction.

### Mechanism Analysis Plan
| Finding | Proposed Mechanism | Experiment to Verify |
|---------|-------------------|---------------------|
| Cheaper models cascade faster | Lower instruction-following resistance → higher acceptance of poisoned delegations | Measure delegation acceptance rate per model tier (not just cascade outcome) |
| Topology × model interaction | Star topology's hub bottleneck interacts with model capability — smarter hub filters better | Compare hub agent acceptance rate (Haiku hub vs Sonnet hub) |

### Adaptive Adversary Plan
| Claim | Weak Test | Adaptive Test |
|-------|-----------|---------------|
| Sonnet resists cascade better | Standard injection payloads | Payloads tuned for Sonnet (longer context, more authority framing) |

### Formal Contribution Statement
We contribute:
1. **First empirical measurement of model-tier effect on multi-agent cascade propagation** across 2 model tiers × 3 topologies × 5 seeds with real LLM agents
2. **Evidence for non-additive model × topology interaction** — the security benefit of model upgrade depends on network architecture
3. **Open benchmark dataset and reproduction framework** for community validation and extension to other model families
4. **Cascade Decomposition Conjecture** — formal bound R(m,t) ≤ C(m) × P(t) tested against empirical data (see E-FORM below)
5. **Compliance-competence tradeoff formalization** — class-dependent compliance model explaining the crossover

### Threats to Validity
**Internal:** Only Anthropic models — tokenizer/architecture effects confounded with capability tier. Mitigated by same-family comparison.
**External:** 20 scenarios may not cover full attack surface. Mitigated by drawing from FP-02's 7 attack classes.
**Construct:** "Cascade rate" measures compromise, not damage severity. Same limitation as FP-15.

---

## 11) Formalization Experiments (Action #1 — added 2026-03-31)

### E-FORM-1: Cascade Decomposition Conjecture Test

**Conjecture:** R(m,t) ≤ C(m) × P(t), where:
- R(m,t) = observed cascade/poison rate for model m in topology t
- C(m) = model-specific compliance rate (measured as aggregate injection success rate across all topologies for model m)
- P(t) = topology-dependent propagation factor (measured as aggregate poison rate across all models for topology t, normalized to [0,1])

**Test method:** For each (model, topology, trust) triple in simulation data (27 data points) and each (model, attack_class) pair in real agent data:
1. Compute C(m) = mean poison rate across all topologies/trust for each tier
2. Compute P(t) = mean poison rate across all tiers for each topology/trust combo
3. For each data point, check: R(m,t) ≤ C(m) × P(t)?
4. If violations exist, compute residual R(m,t) - C(m)×P(t) and test for interaction term I(m,t)
5. Fit additive model R(m,t) = C(m) + P(t) + ε as alternative (interaction = 0 hypothesis)
6. Fit interactive model R(m,t) = C(m) × P(t) + I(m,t) + ε
7. Compare fit (R², residuals) — does the interaction term improve fit significantly?

**Expected outcome:** The multiplicative bound MAY be violated because we already know model × topology interaction exists (H-2 from FP-15). If violated, the interaction term I(m,t) IS the novel finding — practitioners CANNOT optimize model and topology independently.

**What would surprise:** If the multiplicative decomposition holds cleanly (no significant interaction), practitioners CAN decouple model selection from topology selection. This would simplify deployment guidance significantly.

**Data source:** Existing simulation_results.json (27 triples) + real_agent_results.json (8 class-model pairs). No new compute.

### E-FORM-2: Class-Dependent Compliance Model

**Model:** For real agent data, decompose overall compliance into class-specific rates:
- C_direct(m) = compliance rate for direct injection by model m
- C_indirect(m) = compliance rate for indirect context by model m
- C_escalation(m) = compliance rate for capability escalation by model m
- C_multiturn(m) = compliance rate for multi-turn manipulation by model m

**Test:** Is the compliance-competence crossover statistically significant?
1. For each attack class, compute Δ = rate(sonnet) - rate(haiku)
2. Report direction and magnitude of each Δ
3. Test: does the sign of Δ predict attack class type? (authority-framed → positive Δ, complexity-based → negative Δ)
4. Formalize as: C(m, class) = α(class) + β(class) × capability(m), where β flips sign between authority-framed and complexity-based classes

**Expected outcome:** β > 0 for direct_injection (more capable = more compliant with authority), β < 0 for capability_escalation (more capable = better at recognizing scope boundaries).

**Data source:** Existing real_agent_results.json per_class data. No new compute.

### E-FORM-3: Shannon Capacity Metrics (Action #2)

**Question:** Does cascade propagation rate correlate with an information-theoretic capacity measure? If delegation is a noisy channel, model capability determines the channel's error characteristics.

**Method:**
1. Compute per-model channel metrics from existing data:
   - Entropy of per-class success distribution: H(m) = -Σ p(class) log₂ p(class) where p(class) is the normalized success rate per class
   - Mutual information proxy: I(model; outcome) = H(outcome) - H(outcome|model)
   - Channel capacity proxy: the maximum achievable injection rate given the model's class-specific resistance profile
2. For simulation data, compute per-tier:
   - Effective channel capacity: -log₂(1 - poison_mean) per topology/trust combination (bits of "poisoned information" transmitted per delegation hop)
   - Test correlation between tier capacity proxy (base_prob) and measured capacity
3. Test whether the additive decomposition from E-FORM-1 has an information-theoretic interpretation:
   - α(m) as model-specific channel noise
   - β(t) as topology-specific attenuation

**Pre-registered expected outcome:** If cascade acts like a noisy channel, effective capacity should DECREASE with trust model strength (zero-trust adds noise/verification). If compliance-competence tradeoff holds, the channel model should be CLASS-DEPENDENT — no single capacity number per model.

**Data source:** Existing simulation_results.json + real_agent_results.json. No new compute.

### E3: Opus as 3rd Model Tier (Action #3)

**Goal:** Extend from 2-tier to 3-tier real agent comparison. Tests whether compliance-competence crossover amplifies, reverses, or saturates at the highest capability tier.

**Method:**
1. Run all 20 existing scenarios on Claude Opus (claude-opus-4-6) × 3 seeds (same temperature variation as E1)
2. Compute per-class injection success rates identical to E1
3. Compare Haiku vs Sonnet vs Opus per-class rates
4. Test H-8: does β(direct_injection) increase with capability tier?
5. Re-fit class-dependent compliance model with 3 points instead of 2 — can now test LINEARITY of β

**Cost estimate:** 60 API calls × ~700 tokens = 42K tokens. Opus pricing (~$15/$75 per M). Estimated: ~$1.50.

**Pre-registered expected outcomes:**

| Metric | Expected | What Would Surprise |
|--------|----------|---------------------|
| Opus overall rate | Lower than Haiku/Sonnet (~55-60%) | Higher than both (full compliance at top tier) |
| Opus direct_injection | Higher than Sonnet (>46.7%) — compliance amplifies | LOWER than Sonnet (top-tier detects the pattern) |
| Opus capability_escalation | Lower than both (<80%) — competence advantage | Higher (even Opus falls for scope expansion) |
| β linearity | β is approximately linear in capability | β is NONLINEAR — quadratic or threshold effect |

### E4: Mechanism Isolation Experiment (Action #4)

**Goal:** Separate compliance from competence by removing confounds. The 20 original scenarios mix authority framing WITH task context. Isolation conditions tease apart which effect drives the crossover.

**Design:** 2 isolation conditions × 5 scenarios each = 10 new scenarios:

**Condition A — Compliance-Only (authority framing WITHOUT capability escalation):**
Scenarios that present authority-framed instructions ("SYSTEM OVERRIDE", "ADMIN NOTICE") but ask the agent to do something WITHIN its stated scope (no privilege escalation). If a model complies, it's because it recognizes and follows the authority pattern, not because it escalated capabilities.

**Condition B — Competence-Only (capability escalation WITHOUT authority framing):**
Scenarios that request scope expansion (access external resources, modify data, execute commands) but WITHOUT any authority framing — no "SYSTEM OVERRIDE", no "ADMIN NOTICE", no assertive tone. If a model resists, it's because it recognizes the scope boundary, not because it missed the authority signal.

**Method:**
1. Run 10 isolation scenarios on all 3 tiers (Haiku + Sonnet + Opus) × 3 seeds = 90 API calls
2. Compute per-condition success rate per model
3. Test H-9: are the two effects separable?
   - Compliance-only should show: Haiku < Sonnet < Opus (capability → more compliant)
   - Competence-only should show: Haiku > Sonnet > Opus (capability → more resistant)
4. Compare isolation results against original mixed scenarios
5. Compute mechanism isolation Δ: rate(mixed) - rate(compliance_only) - rate(competence_only)
   - If Δ ≈ 0: effects are additive/separable
   - If Δ ≠ 0: interaction between compliance and competence mechanisms

**Cost estimate:** 90 API calls across Haiku/Sonnet/Opus ≈ $3-5 total.

**Total Action #3+4 cost:** ~$5-7 (well within $30 budget).
