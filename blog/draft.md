---
title: "Your Expensive AI Agent Might Be Less Secure Than Your Cheap One"
date: 2026-03-30
categories: ["AI Security"]
audience_side: "of-ai"
---

# Your Expensive AI Agent Might Be Less Secure Than Your Cheap One

We tested 20 injection scenarios on Claude Haiku and Claude Sonnet in a multi-agent cascade benchmark. The result: they have identical overall injection success rates (63.3%) — but the vulnerability pattern is completely different.

Sonnet is 27 percentage points MORE vulnerable to direct authority-framed injection. Haiku is 13 percentage points more vulnerable to capability escalation. We call this the **compliance-competence tradeoff**.

More capable models are better at recognizing authority patterns in injection prompts — and more compliant with them. Less capable models fail to parse the authority framing but are more susceptible to capability escalation because they don't recognize scope boundaries.

**Practical implication:** Model selection for agent systems must be attack-surface-aware, not tier-default. User-facing agents (exposed to direct injection) may be SAFER with cheaper models. Privileged agents (capability escalation risk) should use more capable models.
