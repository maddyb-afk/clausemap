# ClauseMap

**Map a clause under review to public-company contract clauses, and adapt them
to your client's position.**

When negotiating a clause, a lawyer wants to know what other parties actually landed on and executed. General-purpose AI answers from memory and can invent precedent.
ClauseMap answers only from a library of 2,500+ real agreements that companies filed
with the US Securities and Exchange Commission (SEC), covering 13 kinds of commercial
and corporate agreements.

AI output is never brought forth. Every quoted passage is copied by code from the
filed and executed listed-company agreements, so a clause cannot be made up.

Built by Madhav Behl as an open-source legal-engineering project. Version 1 was built
with OpenAI Codex; later versions were built with Claude Code.

## New here?

- **Two minutes, nothing to install.** Read a
  [finished report](demo/limitation-of-liability/output/recommendation.md) on a
  one-sided limitation of liability clause, and the
  [changes it proposes](demo/limitation-of-liability/output/redline.diff).
- **Ten minutes.** Follow [Quick start](#quick-start), run `clausemap serve`, choose
  **Load the worked example**, then **Find precedents**. The search runs on your own
  computer.
- **Checking the claims.** [CLAIMS.md](CLAIMS.md) says what has been verified and what
  has not. [docs/LIMITATIONS.md](docs/LIMITATIONS.md) lists the known problems.

## What it looks like

**Input:** a supplier-friendly limitation of liability clause from a technology
services agreement (a cap of three months' fees, loss of data excluded, no
carve-outs), and the client's confirmed position: the customer wants a cap of at
least 12 months' fees with a fixed floor, and confidentiality, data protection, IP
indemnity and gross negligence outside the cap.

**Output:** a real run of 2026-12-11, with Claude as the model, started from the
workbench's Analyse button. Excerpt from
[`demo/limitation-of-liability/output/recommendation.md`](demo/limitation-of-liability/output/recommendation.md):

> **1. Inspirato Inc — Master Services Agreement** (Section 17, Limitation of Liability)
>
> Exact source quotation, inserted by code from the stored filing:
>
> "17.3 The limitations set forth in Sections 17.1 and 17.2 shall not apply with respect to any of the following: (i) damages occasioned by the fraud or gross negligence of Service Provider and claims that are the subject of indemnification pursuant to Article 16, which damages are uncapped; (ii) damages occasioned by a Party's breach of its obligations with respect to “Confidential Information” (excluding indemnification for such damages/claims) and damages occasioned by a Party's breach of its respective obligation under the Agreement to comply with Applicable Laws as set forth in Article 13, for which each Party’s liability shall be limited to an amount equal to Ten Million Dollars U.S. ($10,000,000) in the aggregate; and (iii) damages occasioned by the negligence of Service Provider (excluding indemnification for such damages/claims), for which Service Provider’s liability shall be limited to Ten Million Dollars U.S. ($10,000,000)."
>
> Why comparable (model analysis, provisional): This is a filed master services agreement with a tiered structure close to the Customer's fallback. Section 17.2 sets a general cap of twelve months' charges. Section 17.3 then puts confidentiality and compliance-with-laws breaches under a separate, higher fixed cap, and leaves Service Provider's fraud or gross negligence and indemnified claims uncapped. The same carve-outs also lift the indirect-loss exclusion in 17.1. It is the only candidate showing a separate super-cap sitting alongside uncapped categories.
>
> Material differences: The super-cap is a fixed dollar figure ($10,000,000), not a multiple of annual fees. Section 17.2 limits the general cap to twelve months' charges "not to exceed" $2,000,000, which is a ceiling and the opposite of the fixed floor the Customer wants. Data protection is not named; the nearest hook is breach of the obligation to comply with Applicable Laws under Article 13, which is not visible. Wilful misconduct is not listed (fraud and gross negligence are). The uncapped fraud and gross negligence carve-out runs one way against Service Provider, as does a $10,000,000 super-cap for Service Provider's ordinary negligence, which the Customer has not asked for. Governing law is recorded as New York; the present matter's law is unknown.
>
> Super-cap for confidentiality and compliance with laws: `mutual`. This supports the fallback structure of a separate, higher cap for confidentiality breaches. It is a fixed sum, not 2-3x annual fees, and covers data protection only if Article 13 reaches it. It binds the customer equally.

The other two precedents are an agreement that leaves confidentiality, data
protection, gross negligence and indemnities outside any limit, and one with a
"greater of" cap. The report also says what the library does not support: no passage
it was shown treats the cost of restoring data as direct loss, so that part of the
proposed clause rests on the lawyer's judgment alone.

How this example was made, so it can be checked:

- The search that day ran on the earlier, smaller library and showed the model 12
  passages. The model's first reply was refused by the checks and its second was
  accepted: it chose three passages, ranked 12th, 7th and 4th, and all three
  quotations matched the stored text exactly.
- The accepted reply is saved unedited (`model-reply.txt`). The report in the
  repository is produced from it by this version's code, which shows each quotation
  as whole sentences and names the filing company. An automated check on GitHub
  rebuilds the report on every change and fails if one character differs.
- The library has since tripled. Today's search, over 3,325 eligible passages, still
  ranks two of the three in its first twelve (6th and 7th) and the third 23rd.
- Labels were corrected after the run: one precedent the model's notes call "of
  unknown execution status" is now recorded as appearing executed, because its
  signature block is now read.

Each run also exports the sources (URLs and hashes), a review log, and a mechanical
redline (`redline.diff`).

## How it works

1. **Corpus.** Public agreements are collected with recorded provenance (source URL,
   SEC accession number, SHA-256 file hashes) and duplicate detection. Each SEC
   exhibit is screened by how it names itself in its opening lines, so amendments,
   terminations, side letters and unrelated filings (loans, offer letters, press
   releases) are left out. The opening of every agreement was then read (by an AI
   assistant, not yet by a lawyer), and documents that were misfiled or not whole
   agreements were removed. Each rejection is recorded with its reason in
   `corpus/sec_candidates.csv` and `corpus/reviewed_decisions.csv`. Every agreement
   is labelled with its type, practice area (commercial or corporate), whether it
   appears to have been signed and, where stated, governing law.
2. **Evidence index.** Documents are normalized and split into 127,981 heading-aware
   clause spans with fixed character offsets, searchable with SQLite full-text search
   across 18 clause categories (termination, limitation of liability,
   indemnification, confidentiality, data privacy, governing law and 12 more).
3. **Intake.** The lawyer supplies the clause (pasted text, `.txt`, `.docx` or a
   text-based PDF) and confirms the client's position before any analysis runs.
4. **Candidate search.** The clause and the confirmed position, in plain language,
   are ranked against every stored span in the category. Each candidate shows why it
   surfaced (heading, shared terms, agreement type, governing law) and what to be
   wary of (standard-form terms, unknown execution status, redactions). The confirmed
   precedent policy is a hard gate, and no single source can fill the list.
5. **Model step.** A large language model (LLM) compares the candidates and proposes
   up to three precedents. It names each by span ID and copies the words it relies
   on; it also drafts three alternatives and a proposed revision.
6. **Deterministic verification.** Code, not the model, finds each copied passage in
   the stored span, replaces it with the stored characters, and discards any
   precedent whose copy it cannot find, whose copy changes or adds words, or whose
   quotation is too short to prove anything. The quotation is widened to the whole
   stored sentence, so "be liable" is shown as "shall not be liable". The finalizer
   then re-checks every offset and exports the report, sources, review log and a
   mechanical redline.

The model can be wrong about relevance. It cannot put words into a quotation: each
one is a continuous run of the stored source text, placed there by code. A sentence
too long to show whole is cut at a semicolon and flagged, so check where such a
quotation starts and stops.

## Quick start

Requires Python 3.9 or later. Run the commands from the repository folder; without installing, `python scripts/clausemap.py` does the same as `clausemap`.

`clausemap build` indexes the 2,500+ agreements in about a minute.

```bash
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip                  # the pip that ships with Python 3.9 is too old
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
  --commercial-role customer --governing-law unknown \
  --preferred-outcome "cap of at least 12 months' fees with a fixed monetary floor; uncapped or super-capped carve-outs for confidentiality and data protection breach, IP indemnity, and gross negligence or wilful misconduct; data restoration costs recoverable as direct loss" \
  --acceptable-fallback "a separate super-cap of 2-3x annual fees for data protection and confidentiality breaches, with gross negligence, wilful misconduct and IP indemnity uncapped" \
  --precedent-policy executed_and_standard_terms --output-dir runs/matter-001
```

This is the matter shown above. A model's reply differs from run to run, so your
report will not be word for word the one in the demo folder.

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

It uses a fictional, non-confidential clause.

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
to its filing. A few other sources used during development are listed by link only, for the
reasons in the [data-access policy](docs/DATA_ACCESS.md#reuse-terms-by-source). A party to an
agreement here who wants its text removed need only ask.
