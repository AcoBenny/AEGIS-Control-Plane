---
name: anre-question-bank-qa
description: Audit ANRE Grade 1/2 question bank imports, stable IDs, answer keys, duplicates, traps, explanations and paragraph mapping; use during ANRE Trainer data consolidation.
---

# ANRE Question Bank QA
1. Inventory exact source files, grade, category, question IDs and versions; preserve choice order and traceable answer keys.
2. Detect duplicates, contradictory answer keys, encoding/diacritics issues and ambiguous wording, with reviewed exceptions.
3. Require exact authoritative didactic paragraph for explanations, not another question-bank answer or guessed standard excerpt.
4. **Before inferring a key from a paragraph, compare exact regulated object, activity, conditional scope and bibliographic grade**, using `anre-source-audit` source-scope gate. A broadly related I7 tube-box paragraph must not overrule PE155-specific service-branch-column rules (NOR032 regression). Mark `SOURCE_SCOPE_MISMATCH`, never auto-correct.
5. If a newer exact-scope source supersedes a generic source used in a previous report, preserve original finding but write a versioned reasoned correction: original wrong paragraph, corrected paragraph, QA evidence and remaining limitations.
6. Keep versioned CSV/JSON output, cross-check totals and orphan/unmapped questions. Preserve separate flags: preliminary source research, independent option QA, edition verified and approved for learning.
7. Exercise answer grading, random order, mistake repetition and offline source popup on actual UI build, without asserting UI runtime tested if it was not.
8. Report verified counts, unresolved conflicts and missing source rights. Never assert all 822 are mapped unless audited.
