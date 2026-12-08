# Continuous original context | source-first contract v0.1.1

When a user asks for a longer original legal or standard passage to reason independently, the deliverable is the **verbatim passage**, not the assistant's summary.

1. Evidence record: `title`, `issuing_authority`, `edition_date`, `article`, `source_url`, `file_sha256_if_available`, `extraction_method`, `original_access_verified`, `reproduction_rights` and `independent_qa_status`.
2. Capture one *complete* original paragraph before the controlling paragraph, the entire controlling paragraph, and one *complete* paragraph afterward. Preserve original capitalization, punctuation, whitespace (except Markdown presentation), diacritics and enumeration. Never invent missing text, and never concatenate parts from different editions. If the text structure is not paragraph-based, use the nearest consecutive numbered units and explain that boundary choice separately **after** presenting the source.
3. Answer formatting where the quote is permitted:

```markdown
## Întrebare
<original question text, unchanged>
A. <original A>
B. <original B>
C. <original C>

## Documentație originală (Source Title, ediția YYYY-MM-DD, art. N)
> [full paragraph immediately before]
>
> [full relevant paragraph, optional **bold** original words]
>
> [full paragraph immediately after]

## Interpretare
[Only after the complete original block. Source URL and verification status may be here.]
```

4. Validate the **rendered** draft against the exact source (not just against a generated summary). If the source was supplied or rights permit, the user should see all three paragraphs; if not, disclose the limit, quote only a short exact passage and link the complete source. In that case status `FULL_VERBATIM_CONTEXT_NOT_DELIVERED`; never mark a success.
5. In Avengers Asamble use `extract_original_context.py` (extractor from UTF-8 **user supplied/local accessible** document, no OCR) and `source_fidelity_gate.py` (checks output). The extractor cannot verify that a paragraph is correct or legal edition applicable. The gate returns `PASS_FORMAT_ONLY` after comparison against the supplied fixture; authentic original source still requires independent review. Both scripts reject missing context/ambiguous source; `source_fidelity_gate.py` returns explicit BLOCKED for reproduction restrictions.
6. Negative tests: missing predecessor, missing successor, changing text/diacritics, inserting commentary inside quote, changing A/B/C, swapping paragraph order, missing edition/locator, external source reproduction forbidden or not independently extracted. They MUST NOT receive a PASS.
7. For legal ANRE study, edition applicability to an exam, imported official answer key and full learner release remain separate gates. Source evidence is not answer-key approval.
