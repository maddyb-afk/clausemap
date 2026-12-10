# ClauseMap evaluation

ClauseMap evaluates retrieval and citation quality, not merely whether a model can
draft plausible language. The principal metric is the proportion of reviewed queries
where a lawyer finds at least one of the top three ClauseMap results genuinely useful.

## Separation and leakage control

- Development cases may be used to revise taxonomy, prompts, search, ranking, and
  abstention.
- Final-test cases are frozen by independent provenance cluster.
- The query document and every document in its provenance cluster must be excluded from
  final-test candidates and recorded in `excluded_documents`.
- Final tests include positive and negative/abstention queries and compare against the
  recorded plain keyword-search baseline.
- Any post-inspection change is recorded in `CHANGELOG.md`; affected results become
  `tuned` until tested against a new untouched set.

No final cases are frozen yet because corpus provenance clusters remain incomplete.
Creating fake cluster IDs merely to produce a benchmark is prohibited.

## Lawyer annotation

Copy `annotation-template.json`, one file per case, after a case and its candidate
snapshot are frozen. A machine may prefill administrative fields only if
`legal_review_status` remains `machine_draft_unvalidated`. The reviewing lawyer checks:

1. whether each result is the selected clause category;
2. whether the exact source citation is supported;
3. whether the result is genuinely useful for the stated search;
4. whether any citation is unsupported;
5. issue-level orientation labels;
6. whether abstention was expected and correctly performed;
7. time to the first useful precedent; and
8. the same top-three usefulness question for the keyword baseline.

Run metrics only after validation:

```bash
clausemap evaluate --cases-dir eval/cases/final_test --labels-dir eval/labels/final_test
```

If no lawyer-validated labels exist, the command returns no metrics and an explicit
warning rather than a zero or manufactured performance result.
