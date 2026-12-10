# Lawyer review: 18 development cases

This folder turns the 18 machine-drafted development cases (one per clause
category) into a sheet a lawyer can complete in about two hours. The answers
become `lawyer_validated` labels, which give the first real ClauseMap metrics.

## What is in the sheets

**`case_sheet.csv`**: 18 rows, one per case. Each row is a real clause from a
public agreement (the "query passage") and the keyword search used for the baseline.

**`review_sheet.csv`**: for each case, the top 3 results from two systems:

- `clausemap`: the candidate search the product itself uses. It is given the query
  passage as the clause, plus the case's agreement type and governing law, and ranks
  the passages in the case's clause category. No client position is supplied, because
  these cases do not have a confirmed one;
- `keyword_baseline`: plain keyword search on the category name, with no category
  filter.

The query document and every document in its provenance cluster are excluded, and
each system returns at most one span per source document. Where a baseline row is
the same span as a ClauseMap row it is marked in `same_as_clausemap_rank`, its text
is blank, and you skip it, because your ClauseMap judgment is copied across. The
script prints how many rows there are when it builds the sheets (108 rows, none
shared, on the v4 corpus of 965 agreements as of 2026-12-11; the same 108 passages as on v3).

`citation_exact_machine_check` is already filled in: the script checks that each
span's text matches the source document character for character at its stored
offsets. You don't need to verify quotations.

## Criteria (answer Y or N)

Imagine you represent a party in a negotiation involving the query passage, and a
junior has handed you each candidate as a precedent.

**case_sheet: `accept_case`**
- **Y**: the query passage is a fair test: a genuine, readable provision of the
  stated category in an agreement, which a lawyer could plausibly want precedent for.
- **N**: reject it (for example: a heading or fragment only, a redacted stub, a
  definition with no operative content, a recital, or plainly the wrong category).
  Rejected cases are excluded from the metrics. Say why in `case_notes`.
- `expected_abstention` is prefilled `N` (precedent should exist). Change it to `Y`
  only if you think a careful system should have returned nothing.
- `represented_party_role` and `seconds_to_first_useful_precedent` are optional.
  The time is how long it took you to reach the first useful candidate.

**review_sheet: `is_correct_category`**
- **Y**: the candidate's operative language actually deals with the case's
  category (for `limitation_of_liability`: it caps, excludes or limits liability or
  damages).
- **N**: it only mentions the topic in passing, is a cross-reference, a heading
  with no substance, a definition, or deals with something else.

**review_sheet: `useful_precedent`**
- **Y**: you would genuinely look at this when drafting or negotiating the query
  provision, because it shows a comparable way of dealing with the same issue that
  you could adapt or cite in negotiation. It needn't favour your client.
- **N**: right category but not useful (too generic, a different deal context that
  makes it irrelevant, garbled or redacted text), or the wrong category.
- A result can be the correct category and still not useful. The headline metric is
  whether **at least one** of the top 3 is useful.

**`orientation_correct`**: leave it as `NA`. These are retrieval-only cases, and no
model orientation analysis is run, so there is nothing to grade.

Use `notes` for anything an engineer should know (for example: "text truncated
mid-sentence", "this is an amendment, not the agreement").

## Suggested workflow

1. Open both CSVs in Excel, Numbers or Google Sheets. Wrap text in
   `matter_summary` and `candidate_text`, and filter `same_as_clausemap_rank` to blanks.
2. For each case: read the query passage in `case_sheet`, decide `accept_case`,
   then grade its rows in `review_sheet`. About 6–8 minutes per case.
3. Save both files as CSV with the same names and columns.

## Ingest and compute metrics

From the repository root (after `clausemap build`):

```bash
# Dry run: checks every answer, validates labels against the schema,
# and prints the metrics. Writes nothing.
python eval/review/ingest_review.py --reviewer "Your Name"

# Write the lawyer-validated labels into eval/labels/development/
python eval/review/ingest_review.py --reviewer "Your Name" --write

# Official metrics
clausemap evaluate --cases-dir eval/cases/development \
  --labels-dir eval/labels/development
```

If any accepted case has a blank or non-Y/N answer, the ingest stops and lists
the rows. `--allow-partial` skips cases whose `accept_case` is still blank, so you
can ingest in batches.

Metrics worth reporting: `top3_lawyer_useful_rate`,
`keyword_baseline_top3_lawyer_useful_rate`, `category_classification_accuracy`
and `exact_citation_accuracy`. `output_schema_consistency` is not meaningful for
retrieval-only cases (it's always 1.0), and `issue_orientation_accuracy` stays null.

These are **development** cases: retrieval may be tuned on them. Report them as
"18-case development sample, lawyer-reviewed", not as a held-out benchmark.

## Regenerating the sheets

The sheets depend on the current index. If the corpus or ranking changes, rebuild
(this overwrites any answers, so ingest first):

```bash
clausemap build
python eval/review/build_review_sheet.py
python -m unittest eval/review/test_ingest_review.py
```
