# Legacy DealBrief evaluation (historical)

This folder is the single-document evaluation experiment from DealBrief, the project ClauseMap grew out of. The current evaluation lives in `eval/`.

Each file in `cases/` identifies an immutable collected document by URL, retrieval
time, and SHA-256. A matching file in `labels/` records one decision for every
taxonomy category. Draft machine labels must retain
`"label_status": "machine_draft_unvalidated"`; only a lawyer's completed review
may change that value to `"human_validated"`.

Prediction files use the same category shape. Compare them only after validation:

```bash
python scripts/evaluate.py docs/archive/legacy-dealbrief-evals/labels docs/archive/legacy-dealbrief-evals/predictions
```

The evaluator refuses draft labels by default and reports no benchmark when there
are no human-validated cases.

