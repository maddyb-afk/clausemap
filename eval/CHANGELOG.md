# Evaluation changelog

Record every change made after inspection of a final test result when the change
affects taxonomy, prompts, retrieval, reranking, issue-level orientation, abstention,
or evaluation procedure.

No final test set has been frozen and no held-out ClauseMap result has been reported.

## Development changes

### 2026-09-21 — Comparator eligibility clarified

- Separated corpus clause-function review from negotiation-retrieval evaluation.
- Made document/context eligibility precede semantic clause matching.
- Restricted standard clickwrap precedents to clickwrap input agreements.
- Added parties/roles, industry, agreement type/subtype, formation class, transaction
  model, relative bargaining context, governing law, execution status, date, and
  provenance to the required comparability analysis.
- Recorded the renewal and fees/payment owner-review findings without treating either
  draft as held-out performance.

No final test set existed and no held-out result was affected.

### 2026-12-10 — Review sheet now grades the product's own search

- The `clausemap` rows in `eval/review/review_sheet.csv` were produced by the old
  category-filtered keyword search using the category name as the query, which
  overlapped the keyword baseline on 44 of 54 rows. They now come from
  `clausemap.retrieval`, the candidate search behind `clausemap run` and the
  workbench, given the query passage as the clause.
- The sheets were regenerated. No reviewer answer had been entered, so none was lost.
- The corpus is being expanded with further SEC exhibits. The sheets must be
  regenerated once more after that, before review starts, and the 18 development
  cases remain development cases.

No final test set existed and no held-out result was affected.

### 2026-12-10 — Review sheet regenerated on the expanded corpus

- The corpus grew from 156 to 958 agreements, and 29 of the earlier 156 were removed
  by the new document-type screens (amendments, terminations, letters, and exhibits
  that do not name themselves as the agreement type searched for).
- None of the 18 development cases, their query passages or their draft labels
  refers to a removed document; all 18 query passages are unchanged.
- `eval/review/review_sheet.csv` was regenerated: 108 candidate rows (54 from
  ClauseMap, 54 from the keyword baseline), every quotation matching its stored
  offsets. The candidates differ from the earlier sheet because there are now far
  more agreements to draw on. No reviewer answer had been entered, so none was lost.
- Review can start from this sheet. If the corpus changes again before the review is
  finished, finish the review first or regenerate and start again; do not mix the two.

No final test set existed and no held-out result was affected.

| Date | Change | Triggering evidence | Affected results | New test-set status |
|---|---|---|---|---|
| — | — | — | — | — |
