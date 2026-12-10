# Manual validation of the first ClauseMap evaluation cases

Last updated: 2026-09-21

Use the first cases as **development cases**, not final-test cases. They may reveal
problems and lead to changes. Do not describe their results as held-out performance.

## Start with the prepared packet

ClauseMap has generated one machine-draft development case for each of the 18 baseline
categories under `eval/cases/development/`, with matching empty review labels under
`eval/labels/development/`. The index is `eval/DEVELOPMENT_SAMPLE.md`. Review, replace,
or reject those drafts; do not assume the machine selection is legally correct.

## Before creating or approving a case

1. Choose one collected agreement and one of the 18 registered categories. Deliberately
   vary categories, agreement types, industries, party roles, and source kinds across
   the first group; this is a review sample, not a declaration of product priority.
2. Open the canonical public source and the local extracted text side by side.
3. Confirm the document title, parties, agreement type/subtype, roles, execution
   status, effective date, governing law, source URL, and completeness relevant to the
   selected category. Enter `unknown` when the source does not establish a fact.
4. Confirm whether every definition, schedule, exhibit, amendment, and cross-reference
   needed to interpret the selected provision is present. An unrelated missing exhibit
   does not disqualify the category.
5. Assign a provenance cluster. Put amendments, sister agreements, substantially
   identical documents, and documents derived from the same material template in the
   same cluster. Do not invent independent clusters to increase a count.
6. Record the reviewer and review date in the corpus manifest. If source extraction
   materially differs from the visible document, flag it and do not use that passage
   until corrected.

## Freeze a development case

1. Copy the structure in `schemas/evaluation-case.schema.json` into a new JSON file
   under `eval/cases/development/`.
2. Use a stable case ID, such as `dev-assignment-001`.
3. Set `split` to `development` and record the actual query document and provenance
   cluster.
4. Record the selected input span and whether a good system should abstain.
5. List the query document and every same-cluster document in `excluded_documents`,
   with the applicable reason.
6. Record `frozen_at`. Do not edit the case silently after running it; record a material
   change in `eval/CHANGELOG.md`.

## Run ClauseMap and the baseline

1. Start a timer before searching.
2. Run ClauseMap with the confirmed agreement type, represented role, category,
   governing law, position, fallback, and permitted source class.
3. Save the top three results or the abstention output, including all span IDs and
   sources.
4. Separately run the frozen plain keyword query against the same eligible candidate
   pool and save its top three results. Do not improve the baseline query after seeing
   ClauseMap's answer.
5. Stop the timer when the first genuinely useful precedent is identified. If none is
   useful, leave the time field `null` and explain why.

## Label each result

Copy `eval/annotation-template.json` to `eval/labels/development/CASE_ID.json`. Leave
`legal_review_status` as `machine_draft_unvalidated` until every check is complete.

For each ClauseMap result, inspect the visible public source and record:

1. `lawyer_useful`: whether the clause is genuinely useful for this specific
   negotiating task—not merely textually similar;
2. `citation_exact`: whether the displayed quotation exactly matches the cited source
   passage and section;
3. `category_correct`: whether the passage actually performs the selected legal
   function;
4. `unsupported_citation`: whether any stated source, section, party, or quotation is
   unsupported;
5. one `orientation_assessments` entry for every material issue label the model used;
   record the model label, your label, correctness, and why; and
6. notes on missing definitions, redactions, agreement status, governing law,
   bargaining context, or other comparability limits.

Repeat the `lawyer_useful` assessment for each keyword-baseline result. Review whether
abstention was expected and whether ClauseMap actually abstained. Confirm that the
output passed its schema.

## Complete validation

1. Re-read the completed label once without looking at the model explanation.
2. Fill in reviewer identity, review date, elapsed time, and review notes.
3. Change `legal_review_status` to `lawyer_validated` only if you personally made the
   legal judgments in the file.
4. Run the evaluation command against the development directories.
5. Treat the output as development evidence only. Record failures and any resulting
   taxonomy, retrieval, orientation, prompt, or procedure change.

## Creating the final test later

Do not freeze a final test until provenance clusters are complete enough to prevent
leakage. Final cases must use clusters absent from development, exclude the entire
query cluster, include positive and negative queries, and preserve the baseline. After
results are inspected, changes make affected results `tuned`; a new untouched set is
required for a new held-out claim.

The number and sampling design needed for a defensible public performance claim still
requires your legal/product judgment. The repository intentionally supplies no
accuracy percentage before that decision and lawyer validation.
