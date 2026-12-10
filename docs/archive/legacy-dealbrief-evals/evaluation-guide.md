# Manual validation guide

Use this procedure for each initial evaluation case. A qualified lawyer should perform
the substantive validation.

1. Run `python scripts/collect.py --company "Company Name"` and then `python scripts/validate_manifest.py`.
2. In `corpus/sources.csv`, confirm the row is `success` and copy its `source_url`, `retrieved_at`, `local_path`, and `content_sha256` into a new `docs/archive/legacy-dealbrief-evals/cases/<case-id>.json`.
3. Open the live first-party page and the local Markdown side by side. Confirm the title, parties, version/effective date, first substantive section, last substantive section, and at least three middle sections. If material text is missing, stop and record an extraction issue instead of labeling.
4. Copy `docs/archive/legacy-dealbrief-evals/labels/anthropic-consumer-terms-2026-09-18.json` to a file matching the new case ID. Keep `label_status` as `machine_draft_unvalidated` while working.
5. Read `docs/archive/legacy-dealbrief-skill/references/clause-taxonomy.md` in full. Review the contract from start to finish once before editing category labels.
6. For each of the 18 category IDs, set `present` to `true`, `false`, or `null`. Use `null` only when the supplied record cannot support a reliable decision. For `true`, enter the exact section/heading and category-specific attributes. For `false`, use a null section and explain any meaningful absence in `notes`.
7. Perform a second pass focused on the common distinctions: warranty vs disclaimer; ownership vs licence; governing law vs forum/dispute process; confidentiality vs privacy; liability limitation vs indemnity; term vs renewal.
8. Check every positive section citation against the local file and the live page. Confirm numbers, notice periods, caps, carve-outs, party direction, and whether incorporated terms were actually reviewed.
9. Resolve or document every uncertainty. Enter the reviewer's name, review date in ISO 8601 format, and role/qualification. Only then change `label_status` to `human_validated`.
10. Have a second reviewer spot-check all positive findings and every `false` for the first three cases. Record disagreements in `notes` and resolve them before treating the label as final.
11. Save a model prediction with the same `case_id` in `docs/archive/legacy-dealbrief-evals/predictions/`. Do not copy the human label into the prediction.
12. Run `python scripts/evaluate.py docs/archive/legacy-dealbrief-evals/labels docs/archive/legacy-dealbrief-evals/predictions`. Report the number of validated cases beside every metric, and do not describe draft-label results as a benchmark.

For the first validation batch, use Anthropic, GitHub, and Zendesk: they represent
consumer, platform, and business SaaS terms and have visibly structured local
extractions. Freeze each case by hash before generating its prediction.

