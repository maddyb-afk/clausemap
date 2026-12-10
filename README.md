# ClauseMap

**Find how real public contracts handle a clause, quote them exactly, and adapt them
to your client's position, with every quotation traceable to its source.**

When negotiating a clause, a lawyer usually wants to know how other parties have
actually drafted it. General-purpose AI answers from memory and can invent
precedent. ClauseMap answers only from a local corpus of 156 public agreements: 125
exhibits filed with the US Securities and Exchange Commission (SEC) through its EDGAR
filing system, and 31 published technology-company terms of service. Its finalizer
refuses to output any quotation that does not match the stored source text exactly.

Built by Madhav Behl, a corporate lawyer (Bar Council of India), as an open-source
legal-engineering project.

## What it looks like

**Input:** a one-sided assignment clause plus the client's confirmed position (the
customer wants free assignment to affiliates and successors; fallback: consent not to
be unreasonably withheld).

**Output** (excerpt from [`demo/output/recommendation.md`](demo/output/recommendation.md)):

> **Precedent 1: Twilio Terms of Service, section 9 (General)**
>
> Exact source quotation: "either party may assign this Agreement or any applicable
> Order Form(s), in whole or in part, without consent"
>
> Affiliate and successor exception: `mutual`, aligns with the requested position.
>
> Material differences: a provider's standard online terms, not evidence of a
> negotiated deal.

Each run also exports the sources (URLs and hashes), a review log, and a mechanical
redline (`redline.diff`).

## How it works

1. **Corpus.** Public agreements are collected with recorded provenance (source URL,
   SEC accession number, SHA-256 file hashes) and duplicate detection.
2. **Evidence index.** Documents are normalized and split into 7,609 heading-aware
   clause spans with fixed character offsets, searchable with SQLite full-text search
   across 18 clause categories (termination, limitation of liability,
   indemnification, confidentiality, data privacy, governing law and 12 more).
3. **Intake.** The lawyer supplies the clause (pasted text, `.txt`, `.docx` or a
   text-based PDF) and confirms the client's position before any analysis runs.
4. **Model step.** A large language model (LLM), whether Claude or an OpenAI model
   through one shared Agent Skill, compares candidates and proposes precedents by
   span ID only.
5. **Deterministic finalizer.** Code, not the model, inserts quotations from stored
   offsets and rejects any citation it cannot verify.

The model can be wrong about relevance. It cannot fabricate a quotation.

## Quick start

Requires Python 3.9 or later.

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
clausemap build                                     # builds the local index
clausemap search --category limitation_of_liability \
  --query "consequential damages" --limit 3
python -m unittest discover -s tests
```

Other commands: `clausemap evidence SPAN_ID --neighbors 1` (exact span with
surrounding context), `clausemap verify-quote SPAN_ID "exact words"`, and
`clausemap --help`. JSON outputs follow the versioned schemas in `schemas/`.

## Demos

- [Limitation of liability, customer-side technology services agreement](demo/limitation-of-liability/README.md)
- [Assignment clause](demo/README.md)

Both use fictional, non-confidential input clauses.

## Use it from Claude or Codex

One canonical skill (`skills/clausemap/SKILL.md`) installs into either tool:

```bash
python scripts/install_skill.py claude --scope project
python scripts/install_skill.py codex --scope project
```

Consistency of outputs across the two platforms has not yet been tested.

## Validation

Lawyer review in progress: 18 development cases, one per clause category; the review
sheet is at [`eval/review/`](eval/review/).

**Results:** _pending. To be filled in once the review is complete (useful top-three
results per case, exact-quotation accuracy, abstentions)._

Already machine-checked: every one of the 108 candidate quotations in the review sheet
matches its stored source offsets character for character.

Known weakness: the keyword baseline uses the category name as its query, so it overlaps
heavily with ClauseMap's results (44 of 54 keyword candidates are identical). Treat the
baseline comparison as indicative, not as evidence of a retrieval advantage.

No performance figure is claimed until the review is finished. See
[`eval/README.md`](eval/README.md) and the
[lawyer validation guide](docs/LAWYER_VALIDATION_GUIDE.md).

## Limitations

- Retrieval uses keyword search with category cues, not semantic search.
- The corpus is not a market survey. Most documents are SEC exhibits, which skew
  towards US public companies, and some are redacted or are amendments.
- Clause-category tags are machine candidates, not lawyer-confirmed labels.
- Not legal advice and not a production system. All output needs lawyer review.

Details: [limitations](docs/LIMITATIONS.md) · [methodology](docs/methodology.md) ·
[data-access policy](docs/DATA_ACCESS.md) ·
[security and privacy](docs/SECURITY_AND_PRIVACY.md) ·
[verified claims](CLAIMS.md) · [build history](docs/archive/README.md)

## Licence

MIT for code and original documentation. Third-party agreement text in
`corpus/documents/` remains the property of its authors and is included for
research and reference; source URLs and filing identifiers are recorded in
`corpus/manifest.csv`.
