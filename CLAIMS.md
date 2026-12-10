# ClauseMap verified claims

Last verified: 2026-12-11

Each statement below can be checked against the repository. ClauseMap grew out of an
earlier project, DealBrief; its archived material is in `docs/archive/`.

## Completed and inspectable

- A versioned, extensible taxonomy of 18 baseline commercial clause categories, with
  neutral definitions and boundary guidance (`taxonomy/clause-categories.v1.json`).
- A source registry of 976 public-source records (`corpus/manifest.csv`): 965 documents
  collected (925 SEC EDGAR exhibits, 31 standard online terms and 9 SEBI standard
  agreements), 11 collection failures recorded, and no records left unattempted.
- SEBI's website was searched for agreements the regulator publishes itself
  (`scripts/discover_sebi_agreements.py`). Of 87 circulars whose titles matched, 9 set
  out a whole agreement (seven listing agreements, a share-transfer-agent tripartite
  agreement, and the depository rights-and-obligations terms); the other 78 are
  recorded with the reason for rejection in `corpus/sebi_candidates.csv` (52
  amendments, 14 circulars about an agreement, 6 with no readable agreement attached,
  6 other). SEBI does not hold companies' own contracts, and none was collected.
- PDF sources are read by `scripts/clean_pdf.py`: page numbers, running headers and
  mis-decoded letterheads are removed, wrapped lines are rejoined into paragraphs,
  and a regulator's covering circular is dropped so the document starts at the
  agreement. A scanned PDF with no text layer is refused; there is no OCR.
- The 925 SEC exhibits ship in `corpus/documents/`. The 31 online terms (each a
  company's own copyrighted page) and the 9 SEBI texts (SEBI's website policy asks
  for permission before reproduction) are kept locally only and are re-fetched with
  `scripts/collect.py --source-kind canonical_web` and `--source-kind regulator_web`.
  The published history has the online terms removed from every version
  (`scripts/make_public_copy.sh`). The maintainer's working copy keeps them in `v1` to
  `v3`, and a pre-push hook (`scripts/hooks/pre-push`) refuses to push any history
  that holds a non-SEC text, tested by a push to a scratch folder, which was stopped
  with nothing sent. Every document has its source
  URL, filing
  metadata and SHA-256 hashes recorded in the manifest. Manifest validation passes:
  every document's recorded hash matches its verified raw download where one is cached.
- The SEC search found 1,523 candidate exhibits across 13 agreement types
  (`corpus/categories.json`). An automatic audit rejected 598 of them and records the
  reason for each in `corpus/sec_candidates.csv`: 409 whose opening lines do not name
  the document as the agreement type searched for (loan agreements, offer letters,
  press releases and the like), 65 terminations or settlements, 62 amendments, 38
  letter agreements, 7 orders under another agreement, 6 term sheets or announcements,
  5 assignments, 4 employment or securities documents, and 2 investor presentations
  found in the pre-publication review. It re-filed 79 exhibits
  under the agreement type they name themselves as.
- The text extractor reads paragraphs set in bare `<div>` blocks as well as `<p>`
  tags. Measured on every cached SEC download, the extracted text covers at least 90%
  of the visible text of every document (before this fix, 243 downloads yielded almost
  no text and 133 stored documents were missing more than 10% of theirs).
- `scripts/collect.py --offline` rebuilds documents from the verified download cache
  without contacting the network.
- Every collected document carries a practice area (901 commercial, 55 corporate, 9
  capital markets) and a machine-assigned agreement type taken from the first title
  the document states.
- A governing law is recorded for 764 of the 965 documents (79%): machine-extracted
  from the text for 755, and for the 9 SEBI forms, which have no governing-law clause,
  taken as India from the source and flagged as implied. Among SEC exhibits, 22 name
  England or the United Kingdom, 15 Canada, 13 Hong Kong, 10 Singapore, 1 Australia
  and 1 India. These values are unvalidated.
- The SEC search can look for a given governing law specifically
  (`--governing-law india`, and likewise England, Singapore, Hong Kong, Australia):
  it pairs each agreement-type search with the usual wording of that law and keeps an
  exhibit only if its own governing-law clause names it. It was run on 2026-12-10 and 11 and found 178 new candidate
  agreements: 74 under English law, 46 Hong Kong, 35 Singapore, 17 Australian and 6
  Indian, as read by machine from each agreement's own clause. They are not yet in
  the corpus.
- `clausemap build` produces a deterministic local index of 50,623 heading-aware source
  spans. Each span carries canonical offsets, document and text hashes, and an
  extraction-pipeline version.
- The corpus audit identifies 39 duplicate relationships and assigns 926 provisional
  provenance clusters without deleting source files.
- Automated screening flags 508 potential executed, non-template, non-duplicate
  agreements across 508 provisional clusters. This is a review queue, not a legal
  validation.
- On this corpus the first candidate search in a clause category takes 0.5 to 2.1
  seconds and a repeat 0.05 to 0.2 seconds, measured on one laptop for five categories.
- All 18 categories return machine-generated search candidates; these are not
  lawyer-validated clause classifications.
- Input accepts pasted text, UTF-8 text files, `.docx` and clean text-based PDFs.
  Scanned-document OCR (optical character recognition) is unsupported.
- The deterministic finalizer inserts exact quotations from stored span offsets,
  rejects unknown spans or invalid offsets, and exports a Markdown recommendation, a
  structured recommendation, sources, a review log and a mechanical diff.
- One canonical `SKILL.md` workflow installs through thin Codex and Claude adapters.
- Two non-confidential demos. The limitation-of-liability demo uses SEC filings and
  reproduces from a fresh copy. The assignment demo uses published online terms,
  which must be fetched first (`scripts/collect.py --source-kind canonical_web`).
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
- 156 automated tests pass (`python -m unittest discover -s tests`), including JSON
  Schema validation of the demo, the taxonomy, all 18 development cases and their
  draft labels, and tests of the search, quotation matching, pipeline and workbench
  server against a small fictional corpus, and tests of the text extractor, the
  document-type screens, the audit and the governing-law extraction.
- An 18-case development packet, one machine-selected case per category across 16
  distinct source documents, prepared for lawyer review. Its review sheet
  (`eval/review/review_sheet.csv`) was regenerated on this corpus on 2026-12-10 from
  the product's own candidate search: 108 rows, every quotation matching its stored
  offsets, no reviewer answers entered yet.

- The one-click analysis was run against a live model once, on 2026-12-11, through
  the workbench button with the Claude Code CLI backend, on the worked example and
  its 12 candidate passages. The reply named three precedents and all three
  quotations matched the stored source text exactly; none was dropped or adjusted.
  It took about five minutes on a slow connection. The first reply was rejected by
  the checks and the automatic retry was accepted; the rejected reply was not kept,
  so the reason is unknown. Rejected replies are now saved in the run folder with
  the reason.

## Pre-publication review (2026-12-11)

Before the first public release, eight independent automated reviewers (AI agents,
each on its own copy) checked the code, security and privacy, the collection scripts,
the README as a newcomer would use it, the workbench through its API, the documents,
a sample of the corpus, and the quotation guarantee. What they found, and what changed:

- Model-written text in the downloadable Markdown report was not escaped, so a reply
  could plant a block that looked like an extra verified quotation. It is now escaped.
  The workbench page was never affected.
- A copy that changed a word (for example "limited" for "unlimited") could still be
  matched to a passage: the stored text was shown, with a warning, but the analysis
  could rest on the changed word. A copy may now leave words out but not change or
  add any. Quotations under 30 characters are refused, a figure or a hyphenated word is not cut in the middle ("$1,000" for "$1,000,000",
  "exclusive" for "non-exclusive"), although a quotation can still begin or end
  part-way through a sentence, and a proposed revision based on a precedent that failed
  verification is withheld instead of being credited to another one.
- About one passage in eight, cut from a long section, was labelled with a sentence
  fragment instead of its section heading. Every passage now carries the heading its section began under; where the headings
  in between were not detected, that heading can be far above the passage and wrong
  for it.
- In about 30 hostile model replies, every quotation shown was a word-for-word part of
  the passage it was credited to.
- Of 40 randomly sampled agreements, 38 were complete agreements of the labelled
  type, 35 had complete and readable text, and 30 had every label (agreement type,
  governing law, execution status) right. The two wrong documents were investor
  presentations filed as confidentiality agreements; the screen now catches such
  presentations and both left the corpus.
- The publishing guard could be bypassed by a push to a remote that already held the
  public copy. That is fixed and was tested with real pushes. The public copy no
  longer carries the review sheet's excerpts of the online terms, and can carry a
  GitHub no-reply address instead of this computer's login.
- A crafted Word file could exhaust memory through XML entity expansion. Such files
  are now refused, as are oversized and malformed ones.

Known issues the review found that are not yet fixed are listed in
[docs/LIMITATIONS.md](docs/LIMITATIONS.md).

## Not yet claimable

- The Claude API backend has not been run against a live model: it needs Python
  3.10 or later and API credentials, and this project's environment has neither.
  The Claude Code CLI backend has been run live once (above), which is not a
  reliability measurement. The custom-command backend and the paste-in route are
  tested.
- The candidate ranking has not been reviewed by a lawyer: the 18-case review sheet
  is ready but unanswered.
- The document-type screens have not been reviewed by a lawyer or checked
  exhaustively. They were checked by reading every rejection in the first pass of
  the amendment, termination, letter, order and assignment screens (159 documents)
  and random samples of about 45 kept and 45 rejected openings. Some complete
  agreements are wrongly rejected (for example where the title follows a long
  confidentiality legend), and some wrong-type documents may remain.
- Agreement types, practice areas and governing-law values are machine-assigned and
  unvalidated; governing law is unknown for 201 documents.
- The deeper SEC search (filings from 2010, up to 400 agreements per type, the
  governing-law search, and tender-offer filings for confidentiality agreements) was
  run on 2026-12-10 and 11. It found 3,724 candidate exhibits, 2,201 of them new, that
  passed the automatic document-type screens. They have not been sampled or checked
  and are not in this version's corpus. The search for confidentiality agreements
  stopped at 365 of 400 when the network connection slowed.
- Contracts that Indian companies must make available to investors under SEBI's
  rules (offer, registrar, escrow, underwriting and shareholders' agreements) are not
  collected. They sit on each company's website behind a click-through disclaimer
  that forbids copying.
- Text read from PDF keeps the PDF's own spacing faults (an occasional split word),
  and tables and signature blocks come out as loose lines. The 9 SEBI documents were
  checked at their openings only.
- Only three model replies have been put through the automated step: the saved demo
  reply, one analysis typed into the paste-in box, and one live run. How often a
  model miscopies a quotation, how often a reply is rejected outright, and how the
  verifier's fallbacks behave at scale, are unmeasured.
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
