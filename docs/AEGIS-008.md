# AEGIS-008 — Contextual strategy and Army of Agents capability expansion
Baseline 5d6b1527cba6de0dc251189329ec1897ca0ec235. Owner requested Army of Agents integration without redundant roles, especially divergent brainstorming and understanding. Resolved source to armyofagents/Army-of-Agents and its linked official ecosystem (not the unrelated Paldom project). ACP remains one coordinator. Saved private plugin 0.1.4 on the same identity, same default prompt, private audience, and unchanged six prior runtime/data files. Package SHA-256 953465c238b4052583806a1dac31ff7468c65a3b60e7c36184a32cc8fcba49cf. Read-back confirmed all changed source blob identities, six prior files exactly equal to GitHub baseline, and compatibility manifest 0.1.4. No duplicate plugin, installation, background fleet, remote server, new permissions, paid inference, Actions, merge or downstream edits.

## Pinned discovery sources
- Main platform: https://github.com/armyofagents/Army-of-Agents — read README, platform not installed.
- Commander skills: https://github.com/armyofagents/AoA-Skills/tree/4c66d9365b17787e5a6162493ee55f1629576f8f/skills — all 11 workflow files inspected at pinned commit. MIT LICENSE blob 92525cae6438bf0000388841a60160ec3cb564e2.
- Agent and curated skill source: https://github.com/armyofagents/aoa-marketplace/tree/985897a5496a67be78857af30a9b76132c90d9ea/content — 12 agent.json manifests, six selected AGENTS.md entries and two curated SKILL.md files read. MIT LICENSE blob 817680c104e59895c91717f43662527b7ba01351. No raw upstream tool or agent bundle imported; entire upstream runtime not security-audited. Original adapted reference includes source/attribution and MIT notices.
- Published catalog https://github.com/armyofagents/aoa-marketplace-cdn/blob/4f016c913b549de7d8d7d73ec77e35fbba329b81/catalog.json, blob 14734e664b82dfeacb8c7af44175c4c8cd7d27de, generated 2026-11-07. Parsed 598 = 12 agents + 581 skills (2 curated, 18 Anthropic, 561 GitHub) + 4 plugins + 1 team. 131 currently visible host skills; 15/15 Superpowers catalog IDs matched existing skill slugs and family. Additional 7 Redis slugs and PDF/security name matches are leads, not proven byte or semantic equivalence. Third-party 579 skill bodies not individually audited; marketplace license is not license for each artifact. Use the pinned catalog on demand, review license, source, permissions, scripts, relevance, overlap and behavior before adoption. No automatic import, unverified recommendations, or catalog entries counted as installed.

## Disposition of all 12 curated agent manifests
| Upstream | ACP disposition | Existing capability or complementary delta |
|---|---|---|
| Adjutant | Adapt | perspective_relay: diverse viewpoints before synthesis; single coordinator, no dispatch loop |
| Chronicler | Adapt | context_bridge: compact scoped routing terms, no additional tracker |
| Engineer | Reuse existing | Superpowers, Avengers implementation, artifact tools |
| Librarian | Adapt | decision_memory: scoped candidate extraction, propose only |
| Memory Keeper | Adapt | decision_memory: conflict/dedup/approval distinction |
| Navigator | Adapt | context_bridge: attach, reference, or defer; no project merge |
| Planner | Reuse existing | task-contract-planner, prompt-architect, writing-plans |
| Reviewer | Adapt into relay | advisory critique; preserve separate independent QA gate |
| Scout | Adapt | context_bridge: prior internal precedent first, existing DRP for external gaps |
| Steward | Adapt | attention_triage: concise read-only attention summary |
| GitHub Issue Triager | Reuse existing / defer native adapter | GitHub read and existing debug/QA; do not install token-requiring AoA integration |
| Senior Engineer | Reuse existing | Superpowers, Avengers, security; no separate agent |

## Disposition of all 11 Commander skills + two curated skills
| Upstream | ACP disposition |
|---|---|
| Brainstorm | idea_stress + perspective_relay extension to existing brainstorming |
| Office Hours | idea_stress: counterfactual, real beneficiary, weakest assumption, minimal test |
| Identity Setup | reuse owner objective lock and prompt-architect; no additional identity service |
| Sprint Planning | reuse task-contract-planner and writing-plans |
| Team Design | reuse ARA, router, discovery and capacity/actual resource check |
| Investigate | reuse systematic-debugging, DRP and evidence gate |
| Spec | reuse task-contract-planner and prompt-architect |
| Discussion Facilitation | decision_memory, context_bridge |
| Daily Triage | attention_triage, existing Mission Control |
| Review Agent Output | reuse QA gate, no second approval authority |
| Delegate & Handoff | reuse project-handoff, ARA, verified actual dispatch only |
| Design Shotgun HTML | html_variants conditional, offline standalone alternatives; extend existing Product Design |
| Thread Extract | decision_memory; no AoA tool or direct memory writes |

Six advisory lenses (not agents, not added mandatory skill profiles) preserve the existing 28-profile router. The strategy admission asks the current AI/context for a source-grounded project briefing, reconciles approved facts, existing/future resources and gaps; real specialized skills contribute to strategy construction before phase-specific contract generation. No simulated independent agent or fabricated availability. One bounded round plus synthesis for material divergent work by default; optional lenses do not replace mandatory evidence gates. Generate only relevant phases and refresh on material changes; owner lock never revised by a briefing.

## Verification
Integrated core/strategy.py adapts prior isolated contextual prototype and delegates routing to existing discovery.assess. Explicit needs select lenses deterministically, no competing registry. Structured contract, owner hash, phase prompts, reported/observed distinction and conflict/review blockers are advisory; caller-provided data is not authenticated. READY_GUIDED is not permission or acceptance. Earlier concept 17 tests incorporated as regression coverage, plus 13 new targeted cases = 30/30 PASS (Python 3.13.5, standard library, local command python -B -m unittest -v test_strategy). Actual output in evidence/aegis-008/strategy-results.log. This is a new integrated module, not 30 independent AI runs. Prior Windows 84/84 evidence retained for exact tested code, no Windows or fresh-session testing of this extension. All original six packaged runtime files byte-identical to baseline.

## Next
Use ACP on an actual project briefing and material brainstorm, collect distinct contributions, preserved requirements, and observed completion. Independent paired AI trial still 0/6. Do not equate role lenses with independent models; no claim of improved outcome, compliance or enforced native action interception. No more mass imports. Audit and add further catalog domains only on concrete gaps, and verify overlapping capabilities before adoption.
