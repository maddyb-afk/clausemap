# Current limitations

Last updated: 2026-12-10

- Corpus metadata is incomplete. Many execution statuses, party roles, governing laws,
  completeness judgments, and provenance clusters remain unknown or unvalidated.
- The corpus is screened automatically, by how each SEC exhibit names itself in its
  first lines. The screens were checked by sampling, not exhaustively and not by a
  lawyer. They wrongly reject some complete agreements (for example one whose title
  follows a long confidentiality legend, or whose title is not among the phrases
  listed for its type in `corpus/categories.json`), and some amendments or unrelated
  documents may still be present. Rejections and their reasons are recorded in
  `corpus/sec_candidates.csv`.
- The corpus is uneven. Confidentiality agreements (15), energy and construction
  agreements (32) and logistics agreements (33) are thin, because few such exhibits
  filed with the SEC are complete agreements of that type. Almost all agreements
  come from US public-company filings; governing law is recorded for 79% of
  documents and about one in seven of those names a non-US jurisdiction.
- Coverage outside the United States is thin. The only non-US source is SEBI, and
  it supplies 9 standard agreements written by the regulator for India's securities
  market, not contracts negotiated between companies. Among SEC exhibits one names
  Indian law and one Australian. There are no agreements from UK, Australian,
  Singapore or Hong Kong registries. A search of SEC filings by governing law found 178 more candidates (6 under Indian
  law), which are not yet in the corpus.
- No comparable public source of negotiated Indian contracts was found that can be
  collected on fair terms. SEBI does not hold them; companies going public post them
  on their own websites behind a disclaimer that forbids copying (see
  `docs/DATA_ACCESS.md`).
- A fresh copy of the repository holds the 925 SEC exhibits only. The 31 online
  terms and 9 SEBI agreements must be fetched again, and online terms change, so the
  few evaluation passages drawn from them (9 of 108 in the review sheet) may not
  match what was reviewed.
- Finding the clause inside an uploaded PDF, or a Word file with automatic
  numbering, is unreliable: the extracted text loses its headings, so ClauseMap can
  take the whole document, or the wrong passage, as the clause. Check the clause it
  shows, or paste the clause itself.
- From the command line, `prepare` and `candidates` work on a single clause; for a
  whole agreement they cannot yet be told which clause to use. The workbench can.
- Labels are machine-read and imperfect. In a sample of 40 agreements, 10 had at
  least one wrong label. Governing law is missed for some wordings ("the Hong Kong
  laws", "State of Maryland law"), some signed agreements are marked as of unknown
  execution status, and the confidentiality category includes employee and
  consultant non-disclosure agreements.
- Agreements published as PDF are read from the PDF's text layer. Words the PDF
  itself splits ("agre ement") stay split, tables and signature blocks become loose
  lines, and a scanned PDF cannot be read at all, since there is no OCR.
- About 4 in 10 SEC exhibits are partly redacted, so commercial terms such as prices
  and caps are often missing from otherwise complete clauses.
- The 30-executed-agreement/15-independent-cluster gate has not been established.
- Counts in `corpus/coverage.json` are deterministic search candidates, not
  lawyer-confirmed clauses or evidence of representativeness.
- Candidate search ranks by keyword overlap (BM25 within the category, plus heading,
  agreement-type, governing-law and execution-status signals). It is not semantic
  search, its weights were tuned by hand on one demo matter, and no evaluation yet
  shows how useful its ranking is to a lawyer. The older `clausemap search` command
  still requires every query word to appear.
- The automated model step tolerates imperfect copying: when a model changes spacing,
  case, or elides the middle of a passage, the verifier shows the continuous stored
  text the copy points to and adds a caveat. That text is always genuine source text,
  but it may be longer than, or not quite, the passage the analysis discusses.
- A stored passage can span several headings. The section label shown for a quotation
  is the nearest heading above it inside that passage, found by pattern matching; it
  can be missing or wrong where the source's headings are irregular.
- For a long agreement, the clause is chosen by grouping numbered headings with their
  sub-clauses. Unnumbered or irregularly numbered documents may need the section
  picked by hand.
- The web workbench is a local, single-user tool with no accounts or access control
  beyond listening on the loopback address. Matters are held in memory and are lost
  when it stops; only exported run files persist.
- Heading detection and PDF extraction are imperfect. Tables, columns, footnotes,
  redactions, definitions, schedules, and cross-references may be separated or ordered
  incorrectly. Scanned PDFs are unsupported.
- Exact quote verification proves that words occur in canonical extracted text. It
  does not prove visible-source fidelity, completeness, or correct interpretation.
- Matter profiling, comparability, orientation, and drafting are model-mediated and
  provisional, not deterministic or lawyer-validated.
- The demo uses standard online terms, not executed negotiated agreements. It is not a
  market survey, benchmark, or enforceability analysis.
- No held-out performance percentage exists. Provenance-cluster assignments and lawyer
  labels are not ready for a valid final test.
- Codex and Claude skill folders install from one source, but cross-platform output
  consistency has not been tested. ChatGPT environments may not expose the local CLI.
- ClauseMap is not legal advice, an AI lawyer, a contract-lifecycle system, or a
  substitute for review of the full agreement, facts, instructions, and law.
