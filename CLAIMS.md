# ClauseMap verified claims

Last verified: 2026-12-10

Each statement below can be checked against the repository. ClauseMap grew out of an
earlier project, DealBrief; its archived material is in `docs/archive/`.

## Completed and inspectable

- A versioned, extensible taxonomy of 18 baseline commercial clause categories, with
  neutral definitions and boundary guidance (`taxonomy/clause-categories.v1.json`).
- A source registry of 187 public-source records (`corpus/manifest.csv`): 156 documents
  collected (125 SEC EDGAR exhibits and 31 standard online terms), 31 collection or
  extraction failures recorded, and no records left unattempted.
- The 156 collected documents ship in `corpus/documents/`, with source URL, filing
  metadata and SHA-256 hashes recorded in the manifest.
- `clausemap build` produces a deterministic local index of 7,609 heading-aware source
  spans. Each span carries canonical offsets, document and text hashes, and an
  extraction-pipeline version.
- The corpus audit identifies four duplicate relationships and assigns 152 provisional
  provenance clusters without deleting source files.
- Automated screening flags 65 potential executed, non-template, non-duplicate
  agreements across 65 provisional clusters. This is a review queue, not a legal
  validation.
- All 18 categories return machine-generated search candidates; these are not
  lawyer-validated clause classifications.
- Input accepts pasted text, UTF-8 text files, `.docx` and clean text-based PDFs.
  Scanned-document OCR (optical character recognition) is unsupported.
- The deterministic finalizer inserts exact quotations from stored span offsets,
  rejects unknown spans or invalid offsets, and exports a Markdown recommendation, a
  structured recommendation, sources, a review log and a mechanical diff.
- One canonical `SKILL.md` workflow installs through thin Codex and Claude adapters.
- A reproducible, non-confidential demo using clearly identified standard online terms.
- `clausemap run` takes a clause and confirmed position to an exported, verified
  recommendation in one command; `clausemap candidates` shows the ranked candidate
  passages without calling a model.
- Candidate search accepts the clause and position in plain language, ranks every
  stored span in the category, applies the confirmed precedent policy as a hard
  gate, limits how many candidates one source can contribute, and records for each
  candidate why it surfaced and what to be wary of (`src/clausemap/retrieval.py`).
- The automated model step asks the model to copy the words it relies on. Code finds
  that copy in the stored span, substitutes the stored characters, and discards and
  reports any precedent whose quotation or span it cannot verify
  (`src/clausemap/quotes.py`, `src/clausemap/model.py`). Each quotation is labelled
  with the heading it sits under in the stored text.
- `clausemap serve` runs a single-user web workbench on this computer only. It
  refuses requests addressed to another host or sent from another site, loads no
  external resources, parses uploads in a temporary folder, and writes run files only
  to `runs/`.
- One end-to-end run with a genuine Claude reply, on the fictional
  limitation-of-liability demo matter (2026-12-10, through the paste-in route in both
  the terminal and the workbench): three precedents proposed, all three quotations
  matched the stored source exactly, and every exported file validated against its
  schema.
- 101 automated tests pass (`python -m unittest discover -s tests`), including JSON
  Schema validation of the demo, the taxonomy, all 18 development cases and their
  draft labels, and tests of the search, quotation matching, pipeline and workbench
  server against a small fictional corpus.
- An 18-case development packet, one machine-selected case per category across 16
  distinct source documents, prepared for lawyer review.

## Not yet claimable

- The Claude API backend and the Claude Code CLI backend have not been run against a
  live model: no API credentials were available and the CLI was signed out when they
  were written. The custom-command backend and the paste-in route are tested.
- The candidate ranking has not been reviewed by a lawyer, and the 18-case review
  sheet was built from the earlier keyword search, not from it.
- Only one model reply has been put through the automated step. How often a model
  miscopies a quotation, and how the verifier's fallbacks behave at scale, is
  unmeasured.
- The workbench has been exercised in one Chromium-based browser. Choosing a `.docx`
  or `.pdf` through the browser's file dialog was not tested by hand (the upload
  endpoint and the parsers are tested separately).
- No lawyer-validated retrieval accuracy, top-three usefulness, citation accuracy or
  time saving has been measured.
- A lawyer has not yet confirmed that at least 30 agreements are executed,
  non-template, independently sourced and sufficiently complete.
- The corpus is not shown to be representative of any market, industry, governing
  law or bargaining position.
- Runtime performance and output consistency in ChatGPT, Claude or other platforms
  have not been tested.
- ClauseMap is not production-ready and does not replace legal review.
