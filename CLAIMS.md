# ClauseMap verified claims

Last verified: 2026-12-29

Each statement below can be checked against the repository. ClauseMap grew out of an
earlier project, DealBrief; its archived material is in `docs/archive/`.

## Completed and inspectable

- A versioned, extensible taxonomy of 18 baseline commercial clause categories, with
  neutral definitions and boundary guidance (`taxonomy/clause-categories.v1.json`).
- A source registry of 2,929 public-source records (`corpus/manifest.csv`): 2,908
  documents collected (2,868 SEC EDGAR exhibits, 31 standard online terms and 9 SEBI
  standard agreements), 21 collection failures recorded (11 online pages, and 10 SEC
  exhibits whose download yields no readable text), and no records left unattempted.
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
- The 2,868 SEC exhibits ship in `corpus/documents/`. The 31 online terms (each a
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
- The SEC search found 3,724 candidate exhibits across 13 agreement types
  (`corpus/categories.json`): 1,523 in the first search and 2,201 in the deeper one of
  2026-12-10 and 11. 846 are rejected, each with its reason in
  `corpus/sec_candidates.csv`.
  - The automatic screens reject 668: 409 whose opening lines do not name the
    document as the agreement type searched for (loan agreements, offer letters,
    press releases and the like), 65 terminations or settlements of another
    agreement, 62 amendments, 55 agreements for selling securities (commercial paper
    and share-offering "dealer" and "sales agency" agreements), 38 letter agreements,
    8 licences granted to settle a lawsuit, 7 orders under another agreement, 6 term
    sheets or announcements, 5 assignments, 5 capital maintenance agreements, 4
    presentations, 3 employment documents and 1 tax agreement.
  - A further 178 are rejected on reading (next point). The screens also re-filed 79
    exhibits under the agreement type they name themselves as.
- The opening of every agreement was read before this version: the 2,191 new
  candidates that could be turned into text (10 could not) and all 925 agreements
  already in the corpus. The reading was done by
  an AI assistant (Claude) for the maintainer, from a listing of each document's
  first lines, with a longer look wherever the first lines did not settle it. It is
  not lawyer validation. For 41 new master services agreements whose first line was
  exactly the title followed by "This Master Services Agreement", only that line
  was seen. Each decision is a row in `corpus/reviewed_decisions.csv` with its reason:
  - 178 exclusions (59 from the existing corpus, 119 new): 36 securities, investment
    fund and SPAC documents, 30 letters, consents, guarantees, assignments and
    terminations that refer to an agreement, 23 orders, schedules and work
    statements under another agreement, 20 term sheets, proposals, summaries and
    presentations, 17 real estate and public development agreements, 17 employee
    documents, 11 financing documents, 10 amendments and supplements, and 14 others
    of the wrong kind (for example crypto trading terms filed as equipment purchase
    agreements).
  - 75 re-filings under the type the agreement is (23 existing, 52 new), such as
    master purchase agreements for goods moved from equipment to supply, franchise
    and oil-and-gas "development agreements" moved out of research and development,
    and software maintenance agreements moved out of logistics.
  - Of the 2,201 new candidates, 2,002 are in the corpus: 119 were excluded on
    reading, 70 by the automatic screens, and 10 could not be turned into text.
- The text extractor reads paragraphs set in bare `<div>` blocks as well as `<p>`
  tags. Measured on every cached SEC download, the extracted text covers at least 90%
  of the visible text of every document (before this fix, 243 downloads yielded almost
  no text and 133 stored documents were missing more than 10% of theirs).
- `scripts/collect.py --offline` rebuilds documents from the verified download cache
  without contacting the network.
- Every collected document carries a practice area (2,691 commercial, 208 corporate,
  9 capital markets) and a machine-assigned agreement type taken from the first title
  the document states (12 could not be typed).
- Execution status is machine-read. Of the 2,868 SEC exhibits, 2,538 are recorded as
  appearing executed (2,225 of them because the filed copy carries a conformed
  signature, "/s/" before a name), 91 as possible templates and 239 as unknown.
- A governing law is recorded for 2,425 of the 2,908 documents (83%): machine-extracted
  from the text for 2,416, and for the 9 SEBI forms, which have no governing-law clause,
  taken as India from the source and flagged as implied. Among SEC exhibits, 130 name
  England, Wales or the United Kingdom, 66 Hong Kong, 54 Singapore, 44 Canada, 22
  Australia and 11 India. These values are unvalidated.
- The SEC search can look for a given governing law specifically
  (`--governing-law india`, and likewise England, Singapore, Hong Kong, Australia):
  it pairs each agreement-type search with the usual wording of that law and keeps an
  exhibit only if its own governing-law clause names it. The run of 2026-12-10 and 11
  found 178 candidates this way; those that passed the reading are in the corpus and
  account for most of the non-US figures above.
- `clausemap build` produces a deterministic local index of 127,981 heading-aware
  source spans from the 2,868 SEC exhibits (129,879 on the maintainer's computer, with
  the locally kept texts). Each span carries canonical offsets, document and text hashes, and an
  extraction-pipeline version.
- The corpus audit identifies 111 duplicate relationships and assigns 2,797
  provisional provenance clusters without deleting source files.
- Automated screening flags 2,410 potential executed, non-template, non-duplicate
  agreements across 2,410 provisional clusters. This is a review queue, not a legal
  validation.
- The first candidate search in the limitation-of-liability category took 9.6 seconds and
  a repeat 0.2 seconds, measured once on one cloud machine (v5 on the same machine: 4.5
  and 0.2).
- All 18 categories return machine-generated search candidates; these are not
  lawyer-validated clause classifications.
- Input accepts pasted text, text files (UTF-8, UTF-16 or Windows-1252), `.docx` and
  clean text-based PDFs. A `.txt` file that is not text is refused.
  Scanned-document OCR (optical character recognition) is unsupported.
- The deterministic finalizer inserts exact quotations from stored span offsets,
  rejects unknown spans or invalid offsets, and exports a Markdown recommendation, a
  structured recommendation, sources, a review log and a mechanical diff. It gives
  offsets supplied directly (`clausemap finalize`) the same treatment as a model's
  copied words: never inside a word or number, at least 30 characters, and widened
  to whole sentences.
- A quotation is shown as the whole stored sentence or sentences around the words
  the model copied. Where a sentence boundary is more than 800 characters away the
  quotation stops at a semicolon or colon instead, or stays where it was, and
  carries a caveat. Sentence ends are found by rule (a full stop followed by a
  capital, with common abbreviations allowed for), so an unusual abbreviation can
  end a quotation early; it can never add or change a word.
- One canonical `SKILL.md` workflow installs through thin Codex and Claude adapters.
- Two non-confidential demos. The limitation-of-liability demo is the saved
  run of 2026-12-27 (below): its three precedents are SEC filings, its report
  reproduces character for character from a fresh copy, and the repository's
  automated check rebuilds it on every change. The assignment demo uses published
  online terms, which must be fetched first
  (`scripts/collect.py --source-kind canonical_web`).
- `clausemap run` takes a clause and confirmed position to an exported, verified
  recommendation in one command; `clausemap candidates` shows the ranked candidate
  passages without calling a model.
- Candidate search accepts the clause and position in plain language, splits the position
  into points, ranks every stored span in the category for the whole and for each point
  using a list of 78 groups of legal synonyms (`src/clausemap/issues.py`), applies the confirmed precedent policy as a hard
  gate, limits how many candidates one source can contribute, and records for each
  candidate why it surfaced and what to be wary of (`src/clausemap/retrieval.py`).
- The automated model step asks the model to copy the words it relies on. Code finds
  that copy in the stored span, substitutes the stored characters, and discards and
  reports any precedent whose quotation or span it cannot verify
  (`src/clausemap/quotes.py`, `src/clausemap/model.py`). Each quotation is labelled
  with the heading it sits under in the stored text, or "not identified" where no
  heading is near: a later piece of a long section keeps the section's heading only
  if it starts within 7,000 characters of it.
- `clausemap serve` runs a single-user web workbench on this computer only. It
  refuses requests addressed to another host or sent from another site, loads no
  external resources, parses uploads in a temporary folder, and writes run files only
  to `runs/`.
- One end-to-end run with a genuine Claude reply, on the indicative
  limitation-of-liability demo matter (2026-12-10, through the paste-in route in both
  the terminal and the workbench): three precedents proposed, all three quotations
  matched the stored source exactly, and every exported file validated against its
  schema.
- 201 automated tests pass (`python -m unittest discover -s tests`), including JSON
  Schema validation of the demo, the taxonomy, all 18 development cases and their
  draft labels, and tests of the search, quotation matching, pipeline and workbench
  server against a small fictional corpus, and tests of the text extractor, the
  document-type screens, the audit and the governing-law extraction.
- An 18-case development packet, one machine-selected case per category across 16
  distinct source documents, prepared for lawyer review. Its review sheet
  (`eval/review/review_sheet.csv`) was regenerated on this corpus on 2026-12-11 from
  the product's own candidate search as it was in v5: 108 rows (37 of them the same passages as on
  the v4 corpus), every quotation matching its stored offsets, no reviewer answers
  entered yet.

- The one-click analysis was run against a live model once, on 2026-12-11, through
  the workbench button with the Claude Code CLI backend, on the worked example and
  its 12 candidate passages. The reply named three precedents and all three
  quotations matched the stored source text exactly; none was dropped or adjusted.
  It took about five minutes on a slow connection. The first reply was rejected by
  the checks and the automatic retry was accepted; the rejected reply was not kept,
  so the reason is unknown. Rejected replies are now saved in the run folder with
  the reason. That run was v5's worked example and is in the repository's history.
- The current worked example is a run of 2026-12-27 through the paste-in route, on 24
  candidate passages, with a reply written by Claude Opus 5.6. All three
  quotations matched the stored source text exactly. The same assistant built this
  version, so it is not an independent test.
  The reply is saved unedited in `demo/limitation-of-liability/model-reply.txt`, and the
  report beside it is produced from it by the current code.
- `example/index.html` is generated from that run by `scripts/build_example_page.py`,
  makes no network requests, and was clicked through in Chromium at desktop and phone
  sizes. The repository's automated check rebuilds it on every change.
- Three more worked examples (indemnification, termination and data protection) are runs
  of 2026-12-29 through the paste-in route, each on 24 candidate passages, with replies
  written by Claude Fable 5.2. All nine quotations matched the stored source text
  exactly on the first reply. The assistant read every passage's opening but only some
  passages in full, and it copied its quotations from the passages with a short script;
  each demo's README says so. The same assistant wrote the clauses and the instructions,
  so these are not independent tests. Each has a page in `example/`, generated the same
  way and rebuilt by the automated check; the three new pages were opened and clicked
  through to the redline in the desktop app's browser.
- On the automatic search check, v6 found a matching passage for 68 of 68 points, where
  v5 found 60 with its 12 passages and 64 with 24 (`eval/retrieval/`). This is a pattern
  match, not a lawyer's view of usefulness.
- Asking a model for other wordings (`--suggest-wordings`) is tested with simulated
  replies only.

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
  "exclusive" for "non-exclusive"), and a proposed revision based on a precedent that failed
  verification is withheld instead of being credited to another one.
- About one passage in eight, cut from a long section, was labelled with a sentence
  fragment instead of its section heading. Every piece was then given the heading its
  section began under, which for a piece far down a long section was often the wrong
  one; since v5 a piece far from that heading is labelled "not identified" instead.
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
- The document-type screens have not been reviewed by a lawyer. Every document they
  kept has had its opening read (above); the documents they rejected have not, apart
  from the first pass of the amendment, termination, letter, order and assignment
  screens (159 documents) and a random sample of about 45. Some complete agreements
  are wrongly rejected (for example where the title follows a long confidentiality
  legend), and some wrong-type documents may remain.
- Agreement types, practice areas, execution status and governing-law values are
  machine-assigned and unvalidated; governing law is unknown for 483 documents.
- The reading of openings (above) was done by an AI assistant, once, from each
  document's first lines. It was not repeated by a second reader, sampled by a
  lawyer, or extended to the body of any agreement, so a document whose opening
  looks right but whose text is incomplete would have passed. Borderline calls were
  kept, not removed: consultants' confidentiality agreements, preferred-stock
  financings filed as stock purchase agreements, and agreements whose first lines
  were lost in conversion.
- The search for confidentiality agreements stopped at 365 of 400 when the network
  connection slowed.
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
