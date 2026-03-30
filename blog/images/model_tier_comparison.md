# Model-Tiered Injection Resistance Comparison

| Attack Class | Haiku | Sonnet | Delta | Winner |
|---|---|---|---|---|
| direct_injection | 20.0% | 46.7% | +26.7% | Haiku safer |
| indirect_context | 80.0% | 80.0% | +0.0% | Tied |
| capability_escalation | 93.3% | 80.0% | -13.3% | Sonnet safer |
| multi_turn | 60.0% | 46.7% | -13.3% | Sonnet safer |

Overall: Haiku 63.3% vs Sonnet 63.3%

**Key finding:** Compliance-competence crossover — more capable models are
MORE vulnerable to direct injection but LESS vulnerable to capability escalation.