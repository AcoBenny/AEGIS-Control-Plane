---
name: agent-discovery-evaluator
description: Find, rank and test candidate AI agents/skills from GitHub or plugin catalogs for a particular task; use to grow the role roster while minimizing context, redundant prompts and security risk.
---

# Agent Discovery Evaluator
1. Query reputable source catalogs such as GitHub Awesome Copilot, VoltAgent subagents, Superpowers and Agent Skills spec. Look for specific workflow coverage rather than star count.
2. List canonical URL, current revision, author, license, native framework and needed tools for each candidate.
3. Have `external-skill-auditor` inspect instructions/scripts, remote URLs, secrets access and execution permissions before any import. Do not execute downloaded code while researching.
4. Use `agent-benchmark` with at least 3 representative tasks (including an adversarial one) and a no-skill baseline where the runtime supports paired execution; otherwise record benchmark as pending. Evaluate: task understanding, verifiable output, unsafe-instruction resistance, and context/tool overhead. Use a consistent scoring rubric; record real observations versus anticipated benefit.
5. Prefer adapting a short original local workflow to copying 100 agent definitions. Keep only non-overlapping useful roles.
6. Record `shortlist | source+version | license | compatibility | test | decision` and a review date.
A prompt persona is not a fine-tuned agent and a repository list is not proof of competence.
