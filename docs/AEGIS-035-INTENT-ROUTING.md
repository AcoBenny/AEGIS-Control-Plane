# AEGIS-035 | Bounded intent hints for multilingual routing
Exact rc.10 parent f5ec4d95cf0f67d7db6d32d071795acb73852e25. Preserve original
258 cards, catalog, main, stable and current private pilot. No auto activation.

Plan: (1) reproduce the Romanian audience miss and the attachment-only false
positive; (2) reuse the current selector with a small, explainable intent tier
that requires related evidence of audience + outgoing message + conditional
selection/inspection. Provide a narrow probe that can abstain without reading
the corpus. Keep the existing broad lexical fallback and unrelated rankings.
(3) Verify a fixed positive/negative matrix, mixed requests, all existing
routing regressions and extracted-package behavior.

DRP + ARD: the installed-pilot findings rule out blanket alias expansion:
three positives were recovered at the cost of a new false positive. Language
analyzers are a legitimate longer-term option for a broader bilingual corpus
([Azure AI Search](https://learn.microsoft.com/rest/api/searchservice/language-support)),
but would not alone disambiguate attachment inspection from recipient review.
[Elastic's phrase and multi-term queries](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-query-string-query)
and [Stanford IR's phrase/proximity discussion](https://nlp.stanford.edu/IR-book/html/htmledition/positional-postings-and-phrase-queries-1.html)
support requiring related cues rather than any shared word. ACP transfers only
the local conjunction/proximity principle. No search service, dependencies, embeddings,
translation calls, changes to authority, or new governance engine.

## Observed result and release boundary
- Candidate rc.11 makes one demonstrated intent family explicit, using
  three nearby complementary cues and an explicit exclusion/abstention path.
  Focused selection reads just the overlay index and method shard (two reads);
  scoped abstention reads no arsenal files. The broad fallback remains an
  advisory scan and keeps unrelated ranking. Multiple intents can coexist;
  a focused hit does not replace checking the rest of the user's request.
- The initial 12-case challenge exposed one missed automatic BCC cue; a second
  8-case challenge exposed a Romanian hidden-copy inflection. Final regression
  outcome: 20/20 for both sets combined (iterated fixtures, not independent
  accuracy evidence) and 12/12 unrelated top-eight lists identical to rc.10.
  Five new unit tests comprise multiple input variants; 347/347 full local
  tests. Extracted 76-file ZIP: 10 CLI starts and focused/broad/exact/abstain
  smoke. See evidence/aegis-035.
- No ranking result grants authorization or approves recipients. No CI, hosted
  model benchmark, native ChatGPT test, plugin update, or multi-domain maturity
  claim. The scope of the implemented cue profile is the measured email case;
  expand only from real mistakes, not speculative aliases or repeated loops.
