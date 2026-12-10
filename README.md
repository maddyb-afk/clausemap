# ClauseMap

**Find how real public contracts handle a clause, quote them exactly, and adapt them
to your client's position, with every quotation traceable to its source.**

When negotiating a clause, a lawyer usually wants to know how other parties have
actually drafted it. General-purpose AI answers from memory and can invent
precedent. ClauseMap answers only from a local corpus of 965 public agreements: 925
exhibits filed with the US Securities and Exchange Commission (SEC) through its EDGAR
filing system, covering 13 kinds of commercial and corporate agreement, 31
published technology-company terms of service, and 9 standard agreements prescribed
by the Securities and Exchange Board of India (SEBI). Its finalizer
refuses to output any quotation that does not match the stored source text exactly.

Built by Madhav Behl, a corporate lawyer (Bar Council of India), as an open-source
legal-engineering project.

## What it looks like

**Input:** a supplier-friendly limitation of liability clause from a technology
services agreement (a cap of three months' fees, loss of data excluded, no
carve-outs), and the client's confirmed position: the customer wants a cap of at
least 12 months' fees with a fixed floor, and confidentiality, data protection, IP
indemnity and gross negligence outside the cap.

**Output** (excerpt from
[`demo/limitation-of-liability/output/recommendation.md`](demo/limitation-of-liability/output/recommendation.md)):

> **Precedent 1: Software License Agreement, filed with the SEC**
>
> Exact source quotation, inserted by code from the stored filing:
>
> "except for liability arising from (i) AGEYE’s indemnification obligations, (ii) breach of confidentiality obligations, or (iii) willful misconduct or fraud, the total aggregate liability of AGEYE and AGEYE’s officers, directors, partners, employees, and subcontractors, to YQAI and any person or entity claiming by or through YQAI, for any and all claims, losses, costs, or damages of any nature whatsoever, including reasonable attorneys’ fees and costs and expert witness fees and costs (collectively, “Losses”), shall not exceed the greater of: 10.2. | the aggregate cash amounts actually paid by YQAI to AGEYE under this Agreement during the twelve (12) months preceding the event giving rise to the claim; or $100,000 USD."
>
> Why comparable (model analysis, provisional): Software licence filed with the SEC in which the provider (AGEYE) licenses software to the customer (YQAI). It contains the exact cap formula the Customer is seeking: the greater of 12 months' fees actually paid and a fixed US$100,000 floor, plus carve-outs from the cap for the provider's indemnification obligations, breach of confidentiality, and wilful misconduct or fraud.
>
> Material difference: However, section 10.3 of the same span brings the provider's IP-infringement liability for third-party claims back under the general cap, so the indemnification carve-out in 10.1 does not in practice uncap the IP indemnity.
>
> Cap amount and floor: `favours_represented_party`. Matches the preferred position: 12-month lookback with a fixed monetary floor.

Each run also exports the sources (URLs and hashes), a review log, and a mechanical
redline (`redline.diff`).

## How it works

1. **Corpus.** Public agreements are collected with recorded provenance (source URL,
   SEC accession number, SHA-256 file hashes) and duplicate detection. Each SEC
   exhibit is screened by how it names itself in its opening lines, so amendments,
   terminations, side letters and unrelated filings (loans, offer letters, press
   releases) are left out, and each rejection is recorded with its reason in
   `corpus/sec_candidates.csv`. Every agreement is labelled with its type, practice
   area (commercial, corporate or capital markets) and, where stated, governing law.
   Agreements published as PDF (the SEBI ones) are read from the PDF's text.
2. **Evidence index.** Documents are normalized and split into 50,623 heading-aware
   clause spans with fixed character offsets, searchable with SQLite full-text search
   across 18 clause categories (termination, limitation of liability,
   indemnification, confidentiality, data privacy, governing law and 12 more).
3. **Intake.** The lawyer supplies the clause (pasted text, `.txt`, `.docx` or a
   text-based PDF) and confirms the client's position before any analysis runs.
4. **Candidate search.** The clause and the confirmed position, in plain language,
   are ranked against every stored span in the category. Each candidate shows why it
   surfaced (heading, shared terms, agreement type, governing law) and what to be
   wary of (online terms, unknown execution status, redactions). The confirmed
   precedent policy is a hard gate, and no single source can fill the list.
5. **Model step.** A large language model (LLM) compares the candidates and proposes
   up to three precedents. It names each by span ID and copies the words it relies
   on; it also drafts three alternatives and a proposed revision.
6. **Deterministic verification.** Code, not the model, finds each copied passage in
   the stored span, replaces it with the stored characters, and discards any precedent whose copy it cannot find, whose copy changes or adds
   words, or whose quotation is too short to prove anything. The finalizer then re-checks every offset and exports
   the report, sources, review log and a mechanical redline.

The model can be wrong about relevance. It cannot put words into a quotation: each
one is a continuous run of the stored source text, placed there by code. Do check
where a quotation starts and stops, since a cut can change its sense.

## Quick start

Requires Python 3.9 or later. Run the commands from the repository folder; without installing, `python scripts/clausemap.py` does the same as `clausemap`.

A fresh copy indexes the 925 SEC agreements (48,725 passages). The 31 published
online terms and 9 SEBI agreements are not in the repository; fetch them with
`python scripts/collect.py --source-kind canonical_web` and
`--source-kind regulator_web`, then run `clausemap build` again.

```bash
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
clausemap build                                     # builds the local index
clausemap search --category limitation_of_liability \
  --query "consequential damages" --limit 3
python -m unittest discover -s tests
```

## Run a clause end to end

**In the browser.** Start the local workbench:

```bash
clausemap serve
```

It opens `http://127.0.0.1:8377`. Paste a clause or upload the agreement, pick the
category, confirm who you act for and what they want, and choose **Find precedents**.
Review the candidate passages, untick any you do not want considered, then run the
analysis. The report shows each precedent's quotation exactly as stored, an
issue-by-issue orientation table, three drafting alternatives, a proposed revision as
a redline, and how every quotation was verified. Everything can be downloaded or
printed. **Load the worked example** fills the form with a fictional matter.

**From the terminal.** One command from clause to exported report:

```bash
clausemap run --file demo/limitation-of-liability/sample-agreement.txt --category limitation_of_liability \
  --agreement-type "services agreement" --represented-party Customer \
  --commercial-role customer --governing-law "New York" \
  --preferred-outcome "cap of 12 months' fees; data breach uncapped" \
  --acceptable-fallback "super-cap of 2x fees for data breach" \
  --precedent-policy executed_only --output-dir runs/matter-001
```

Use `--stdin` in place of `--file` to pipe the clause in; clause text is never passed
as a command-line argument. `clausemap candidates --prepared FILE` shows the ranked candidates without calling a model
(prepare a single clause for this; for a whole agreement, use the workbench, which lets
you choose the clause).

**Connecting a model.** The analysis step needs a language model. ClauseMap uses the
first of these it finds, or the one you select:

| Backend | Set-up |
| --- | --- |
| Claude API | `pip install -e ".[api]"` (Python 3.10+) and `ANTHROPIC_API_KEY`, or `ant auth login` |
| Claude Code CLI | `claude` installed and signed in (`/login`) |
| Custom command | `CLAUSEMAP_MODEL_COMMAND` set to a program that reads the prompt on standard input and prints the reply |
| Any chat model, by hand | In the workbench, **Copy prompt** and paste the reply back; in the terminal, `--backend manual`, then `--model-reply FILE` |

Whichever route is used, the reply goes through the same verification before
anything is shown.

**Confidentiality.** The workbench listens only on this computer and refuses requests
from other sites. The search step is entirely local. The analysis step sends your
clause, your instructions and the ticked public passages to the model you chose, so
use a model you are permitted to use for the matter. Uploads are parsed in a
temporary folder and deleted; run files are written only to the git-ignored `runs/`
folder.

Other commands: `clausemap evidence SPAN_ID --neighbors 1` (exact span with
surrounding context), `clausemap verify-quote SPAN_ID "exact words"`, and
`clausemap --help`. JSON outputs follow the versioned schemas in `schemas/`.

## Demos

- [Limitation of liability, customer-side technology services agreement](demo/limitation-of-liability/README.md)
- [Assignment clause](demo/README.md): its precedents are published online terms, which are not in the
  repository; fetch them first (see the demo's README)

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

The sheet grades the same candidate search the product uses, against a plain keyword
baseline that searches on the category name. The baseline is deliberately simple, so
treat the comparison as indicative, not as evidence of a retrieval advantage.

No performance figure is claimed until the review is finished. See
[`eval/README.md`](eval/README.md) and the
[lawyer validation guide](docs/LAWYER_VALIDATION_GUIDE.md).

## Limitations

- Retrieval ranks by keyword overlap (BM25 with category cues and document
  metadata), not semantic search. The ranking is a starting point, not a judgment
  of legal relevance.
- When a model paraphrases instead of copying, the verifier shows the continuous
  stored passage its copy pointed to and says so; the lawyer must confirm it is the
  passage the analysis describes.
- The workbench is a single-user local tool. It has no accounts, no matter history
  beyond the files in `runs/`, and has not been tested with a live model on every
  backend (see [verified claims](CLAIMS.md)).
- The corpus is not a market survey. Most documents are SEC exhibits, which skew
  towards US public companies and US governing law, and about 4 in 10 are partly
  redacted. Indian law is represented by 9 regulator-written standard forms and one
  SEC exhibit, not by negotiated Indian contracts. The screens that keep out amendments and unrelated filings are
  automatic and were checked by sampling, not by reading every document.
- Clause-category tags are machine candidates, not lawyer-confirmed labels.
- Finding the clause inside an uploaded PDF, or a Word file with automatic numbering,
  is unreliable because the extracted text loses its headings. Check the clause
  ClauseMap shows, or paste the clause itself.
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

Only the agreements filed with the SEC are part of the repository, each with a link
to its filing. The published online terms and the SEBI agreements are listed by
link and kept on the local computer only; `corpus/README.md` says how to fetch them.
The reasons are in the
[data-access policy](docs/DATA_ACCESS.md#reuse-terms-by-source). A party to an
agreement here who wants its text removed need only ask.
