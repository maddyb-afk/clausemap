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

- **Two minutes, nothing to install.** Open the
  [live example](https://maddyb-afk.github.io/clausemap/): it is the real workbench
  with one finished example saved inside it, a one-sided limitation of liability
  clause with the clause redlined. There are three more:
  [indemnification](https://maddyb-afk.github.io/clausemap/indemnification.html),
  [termination](https://maddyb-afk.github.io/clausemap/termination.html) and
  [data protection](https://maddyb-afk.github.io/clausemap/data-protection.html).
  The same pages are in [`example/`](example/) and work offline once downloaded. Or
  read the first one as a
  [finished report](demo/limitation-of-liability/output/recommendation.md).
- **Ten minutes.** Follow [Quick start](#quick-start), run `clausemap serve`, choose
  **Load the worked example**, then **Find precedents**. The search runs on your own
  computer.
- **Checking the claims.** [CLAIMS.md](CLAIMS.md) says what has been verified and what
  has not. [docs/LIMITATIONS.md](docs/LIMITATIONS.md) lists the known problems.

## What it looks like

**Input:** a supplier-friendly limitation of liability clause from a technology
services agreement governed by New York law (a cap of three months' fees, loss of data
excluded, no carve-outs), and the client's confirmed position: the customer wants a cap
of at least 12 months' fees with a fixed floor; confidentiality, data protection, IP
indemnity and gross negligence outside the cap; and data restoration costs recoverable.

**Output:** the clause redlined for the customer, with the precedents behind it. This is
a run of 2026-12-27, with Claude Opus 5.6 as the model, through the copy-and-paste route.
Two excerpts from the
[full report](demo/limitation-of-liability/output/recommendation.md):

> **Redline** (generated drafting; <del>deleted</del>, <ins>added</ins>)
>
> 12.2 Liability Cap. <ins>Subject to Section 12.3,</ins> Supplier's total aggregate liability arising out of or in connection with this Agreement, whether in contract, tort (including negligence), breach of statutory duty or otherwise, shall not exceed the <del>Fees actually paid</del><ins>greater of (a) \[US$ amount\] and (b) the Fees paid and payable</ins> by Customer to Supplier under this Agreement during the <del>three (3)</del><ins>twelve (12)</ins> months immediately preceding the event giving rise to the claim.
>
> 12.3 <del>Application.</del><ins>Exceptions.</ins> The limitations and exclusions in this Section 12 <ins>do not apply to a party's liability for: (a) breach of Section 9 (Confidentiality); (b) in Supplier's case, breach of Section 10 (Data Protection); (c) in Supplier's case, its obligations under Section 11 (Indemnities) for third-party claims of infringement or misappropriation of intellectual property; (d) gross negligence or wilful misconduct; or (e) fraud, or any other liability that cannot be limited or excluded under applicable law. Otherwise they</ins> apply to all claims, <del>including claims under Section 9 (Confidentiality), Section 10 (Data Protection) and Section 11 (Indemnities),</del> and apply notwithstanding any failure of essential purpose of any limited remedy.
>
> <ins>12.4 Data Restoration Costs. The reasonable costs of restoring, recovering or recreating any \[Customer data\] that is lost, corrupted or destroyed, to the extent caused or contributed to by Supplier, are direct losses recoverable by Customer and are not excluded by Section 12.1. Unless Section 12.3 applies, they count towards the cap in Section 12.2.</ins>

> **Precedent 3. Levi Strauss & Co — Master Services Agreement** (Section 27.2, Direct Damages)
>
> Exact source quotation, inserted by code from the stored filing:
>
> For the purposes of this Agreement, the Parties agree that direct damages shall include the reasonable: (i) costs of reconstructing or reloading data (including such reconstruction costs as are allocated pursuant to Section 13.1 ); (ii) costs of implementing and performing work-arounds regarding a service failure; (iii) costs of replacing lost, stolen or damaged goods or materials; (iv) costs to procure replacement services from an alternate source as a result of a failure to perform, to the extent in excess of the applicable Charges; (v) overtime, straight time and other related expenses as a result of a failure to perform; (vi) payments or penalties imposed by a governmental or regulatory body as a result of a failure to comply; (vii) costs incurred by LS&Co. in transitioning the Services to another supplier or to LS&Co.’s internal staff in connection with LS&Co.’s termination of this Agreement in whole or in part in accordance with Section 23.4(a) ; and (viii) attorney’s fees.
>
> Material differences (model analysis, provisional): Governing law is recorded as California, not New York. The list is wider than Customer's instruction: it also covers work-arounds, replacement services, overtime, regulatory penalties, transition costs and attorney's fees. The number of months in the general cap is redacted, so the passage does not help with the amount. Section 13.1, which allocates some reconstruction costs, is not visible.

The other two precedents are an agreement with a cap at the greater of US$5 million and
twelve months' payments, and one that leaves confidentiality, data protection, indemnities
and gross negligence outside any limit. The report also says what the passages it was
shown do not support: none sets a separate cap as high as the client's fallback of 2-3
times annual fees, and the nearest has eighteen months' charges.

How this example was made, so it can be checked:

- The search showed the model 24 of 3,325 eligible passages. The reply chose three,
  ranked 13th, 9th and 14th, and all three quotations matched the stored text exactly.
- The reply was written by the same AI assistant that built this version, so it is a
  demonstration and not an independent test. An earlier run (v5) had reported no support
  for treating data restoration costs as direct loss; the library did contain some, which
  is what prompted this version's change to the search.
- The accepted reply is saved unedited (`model-reply.txt`). An automated check on GitHub
  rebuilds the report from it on every change and fails if one character differs.

Each run also exports the sources (URLs and hashes), a review log, and the redline
as a `.diff` file.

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
4. **Candidate search.** The confirmed position is split into its separate points (the
   cap, the floor, each carve-out). Every stored span in the category is ranked for the
   position as a whole and again for each point, and the places in the list are shared
   between them, so a passage that settles one point is not lost because it is silent on
   the others. A published list of
   [legal synonyms](taxonomy/legal-synonyms.v1.json) lets "data restoration costs" find
   "costs of recreating or reloading data". Optionally, a model first suggests further
   wordings. Each candidate shows why it
   surfaced (heading, shared terms, agreement type, governing law) and what to be
   wary of (standard-form terms, unknown execution status, redactions). Recorded
   duplicates are left out, and no single source can fill the list. From the command
   line, `--precedent-policy executed_only` also leaves out anything that does not
   appear executed.
5. **Model step.** A large language model (LLM) compares the candidates and proposes
   up to three precedents. It is shown 24 passages by default. It names each by span ID
   and copies the words it relies on; it also drafts three alternatives and a proposed
   revision.
6. **Deterministic verification.** Code, not the model, finds each copied passage in
   the stored span, replaces it with the stored characters, and discards any
   precedent whose copy it cannot find, whose copy changes or adds words, or whose
   quotation is too short to prove anything. The quotation is widened to the whole
   stored sentence, so "be liable" is shown as "shall not be liable". The finalizer
   then re-checks every offset and exports the report, sources and review log.
   The redline is made by code too, by comparing your clause with the proposed revision.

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
analysis. The report opens with your clause redlined, then shows each precedent's
quotation exactly as stored, an issue-by-issue orientation table, three drafting
alternatives, and how every quotation was verified. Everything can be downloaded or
printed. **Load the worked example** fills the form with an indicative matter.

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
clause, your instructions and the ticked public passages to the model you chose. If you
turn on "Ask the AI for other wordings first" (`--suggest-wordings`), what the client
wants is sent to the model before the search as well, but not the clause. So
use a model you are permitted to use for the matter. Uploads are parsed in a
temporary folder and deleted; run files are written only to the git-ignored `runs/`
folder.

Other commands: `clausemap evidence SPAN_ID --neighbors 1` (exact span with
surrounding context), `clausemap verify-quote SPAN_ID "exact words"`, and
`clausemap --help`. JSON outputs follow the versioned schemas in `schemas/`.

## Demos

- [Limitation of liability, customer-side technology services agreement](demo/limitation-of-liability/README.md)
- [Indemnification, licensee-side software license](demo/indemnification/README.md)
- [Termination, customer-side services agreement](demo/termination/README.md)
- [Data protection, customer-side services agreement](demo/data-protection/README.md)

Each uses an indicative, non-confidential clause, and each has a page in `example/`
that opens in a browser with nothing installed.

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

The sheet grades the candidate search as it was in v5, against a plain keyword
baseline that searches on the category name. The baseline is deliberately simple, so
treat the comparison as indicative, not as evidence of a retrieval advantage.

**Search check (automatic, not a lawyer's review).** Seven clause types, each with the
same instructions in two different wordings. For every point in the instructions, a text
pattern checks whether any candidate deals with it:

| | v5 (12 passages) | v5 (24 passages) | v6 (24 passages) |
| --- | --- | --- | --- |
| Points with at least one matching passage | 60 of 68 | 64 of 68 | 68 of 68 |
| Results that stay the same when the instructions are reworded, liability clause | 50% | 58% | 79% |
| The same, average of six other clause types | 31% | 36% | 52% |

The patterns and the search were written by the same AI assistant, and results on all
seven were seen while the search was being adjusted, so read this as a check that it
improved, not as a measure of quality. Details: [`eval/retrieval/`](eval/retrieval/README.md).

No figure for usefulness to a lawyer is claimed until the review is finished. See
[`eval/README.md`](eval/README.md) and the
[lawyer validation guide](docs/LAWYER_VALIDATION_GUIDE.md).

## Limitations

- Retrieval matches words and listed synonyms, not meaning. It does not understand a
  clause, and it cannot tell one that grants a point from one that refuses it. The
  synonym list was written with an AI assistant and has not been reviewed by a lawyer.
  The ranking is a starting point, not a judgment of legal relevance.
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
