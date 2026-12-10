# ClauseMap quality assurance

This page explains what ClauseMap's automated tests check, what they cannot establish,
and where human and lawyer review enter the process.

## What an automated test is

An automated test is a small controlled experiment written in code:

1. create or load a known input;
2. run one part of ClauseMap;
3. compare the actual result with an expected result; and
4. fail visibly if they differ.

For example, a quotation test creates a short fictional agreement, indexes it, asks
the recommendation exporter to use a particular source span, and checks that the
displayed quotation is copied exactly from stored canonical text. A second test gives
the exporter impossible quote offsets and checks that it stops rather than inventing
or truncating a quotation.

Automated tests protect deterministic behaviour. They do not prove that a legal
interpretation is correct.

## Current automated coverage

The current suite contains 50 tests in four broad groups.

### 1. Collection, extraction, and provenance — 33 tests

These check matters such as:

- stable document IDs and hashes;
- cache-integrity checks and rejection of tampered files;
- HTML navigation removal without deleting substantive text;
- reproducible text normalisation and stable source spans;
- preservation of headings;
- loud failure on unusably short extraction;
- manifest requirements and recorded failure reasons;
- identification of amendments, web terms, and likely agreement types;
- SEC discovery filters and configured identifying user agent; and
- confidential `.txt`, `.docx`, PDF, and pasted-text handling.

### 2. Search, quotation, and export — 3 tests

These check that ClauseMap can:

- build a local index and find a relevant stored passage;
- retrieve a passage by stable span ID;
- verify a real quotation and reject invented text;
- insert quotations from stored text rather than accepting model-retyped text;
- reject impossible quote offsets; and
- produce the expected recommendation, source, review-log, and mechanical-diff files.

### 3. Evaluation safeguards — 6 tests

These check that ClauseMap:

- does not publish performance metrics from unvalidated machine labels;
- calculates top-three usefulness and citation metrics only from lawyer-validated
  labels;
- detects development/final-test provenance-cluster leakage;
- keeps query documents out of their own candidate results; and
- handles section matching and provisional case preparation consistently.

### 4. Schemas, taxonomy, and skill packaging — 8 tests

These check that:

- the JSON schemas themselves are valid;
- checked-in examples and all 18 draft cases conform to those schemas;
- the taxonomy has 18 unique baseline categories and remains open to additions;
- each category has a definition, boundaries, and structured attributes;
- indemnity retains cap-interaction and settlement-safeguard fields;
- the Agent Skill has valid portable metadata; and
- platform adapters point to the same canonical skill rather than divergent legal
  workflows.

## How to run the tests

From the repository directory:

```bash
source .venv/bin/activate
python -m unittest discover -s tests -p 'test_*.py' -v
```

Each line ending in `ok` is one passed experiment. `FAIL` means the code ran but
produced the wrong result. `ERROR` means the experiment could not complete, commonly
because of a programming or setup problem. The final line gives the number run and the
overall result.

The test files live in `tests/`. They use Python's built-in `unittest` framework. A
test method begins with `test_`; assertions such as `assertEqual`, `assertTrue`, and
`assertRaises` state the expected behaviour.

## Other QA layers

Automated tests are only the first layer.

1. **Schema validation:** checks that required fields exist and values have the
   expected form.
2. **Provenance validation:** checks URLs, document IDs, hashes, source offsets, and
   extraction versions.
3. **Manual source inspection:** compares extracted text with the visible public
   source and looks for missing schedules, broken headings, redactions, or extraction
   errors.
4. **Lawyer review:** determines whether classification, interpretation,
   comparability, orientation, and practical usefulness are legally sound.
5. **Held-out evaluation:** after labels are frozen, tests retrieval on independent
   provenance clusters and compares it with a plain keyword-search baseline.
6. **Cross-platform testing:** runs the same fixtures through each actually available
   host. Adapter existence alone is not proof of equivalent behaviour.

## What is not yet proven

Passing the suite does not establish that:

- the corpus is legally representative;
- a retrieved precedent is genuinely comparable or useful;
- the model's legal analysis is correct;
- every public document was extracted perfectly;
- every relevant jurisdictional rule is current;
- the workflow is production-ready;
- Claude, ChatGPT, Codex, and Astra for Law produce equivalent results; or
- ClauseMap has a measurable accuracy rate.

Those claims require source inspection, lawyer-labelled cases, held-out evaluation,
and actual platform testing. Until then, ClauseMap should report deterministic test
results and legal-validation status separately.

