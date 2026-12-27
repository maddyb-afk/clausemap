# Current limitations

Last updated: 2026-12-11

- Corpus metadata is incomplete. Many execution statuses, party roles, governing laws,
  completeness judgments, and provenance clusters remain unknown or unvalidated.
- The corpus is screened automatically, by how each SEC exhibit names itself in its
  first lines, and the opening of every agreement the screens kept was then read by
  an AI assistant, which removed 178 and re-filed 75 (`corpus/reviewed_decisions.csv`).
  No lawyer has checked either step, the reading looked at first lines only, and it
  was done once. The screens wrongly reject some complete agreements (for example
  one whose title follows a long confidentiality legend, or whose title is not among
  the phrases listed for its type in `corpus/categories.json`), and rejected
  documents were not re-read. Rejections and their reasons are recorded in
  `corpus/sec_candidates.csv`.
- Some documents were kept although a lawyer might not want them as precedent: about
  40 preferred-stock and other share financings filed as "stock purchase agreements"
  among the corporate transactions, consultants' and director nominees'
  confidentiality agreements, pipeline tariff service agreements, and a few
  agreements whose first lines were lost when the filing was converted to text.
- The corpus is uneven. Logistics and maintenance agreements (59), equipment
  agreements (68), SaaS and data agreements (77) and energy and construction
  agreements (84) are thin beside licences (413) and services agreements (394).
  Almost all agreements come from US public-company filings; governing law is
  recorded for 83% of documents and about one in five of those names a non-US
  jurisdiction.
- Coverage outside the United States is thin. The only non-US source is SEBI, and
  it supplies 9 standard agreements written by the regulator for India's securities
  market, not contracts negotiated between companies. Among SEC exhibits, 130 name
  English, Welsh or UK law, 66 Hong Kong, 54 Singapore, 22 Australian and 11 Indian
  law, most of them found by a search of SEC filings by governing law. There are no
  agreements from UK, Australian, Singapore or Hong Kong registries.
- No comparable public source of negotiated Indian contracts was found that can be
  collected on fair terms. SEBI does not hold them; companies going public post them
  on their own websites behind a disclaimer that forbids copying (see
  `docs/DATA_ACCESS.md`).
- A fresh copy of the repository holds the 2,868 SEC exhibits only. The 31 online
  terms and 9 SEBI agreements must be fetched again, and online terms change, so the
  few evaluation passages drawn from them (6 of 108 in the review sheet) may not
  match what was reviewed.
- Finding the clause inside an uploaded PDF, or a Word file with automatic
  numbering, is unreliable: the extracted text loses its headings, so ClauseMap can
  take the whole document, or the wrong passage, as the clause. Check the clause it
  shows, or paste the clause itself.
- From the command line, `prepare` and `candidates` work on a single clause; for a
  whole agreement they cannot yet be told which clause to use. The workbench can.
- Labels are machine-read and imperfect. In a sample of 40 agreements taken at v4, 10
  had at least one wrong label. Governing law is missed for some wordings ("the Hong
  Kong laws", "State of Maryland law"). An agreement is recorded as appearing
  executed when its filed copy shows a signature ("/s/" before a name) or says it is
  an execution copy; nobody has checked a signature page, and 239 exhibits remain of
  unknown status. Employee non-disclosure agreements found on reading were removed,
  but consultants' agreements remain in the confidentiality category.
- About one document in four (742 of 2,868) has more than half its text in very long
  paragraphs, because the filing's layout did not survive conversion (634 of them
  come from one filing agent, accession numbers beginning 0001193125). Their passages are cut by length, so section labels are
  often missing, and stray page numbers, footers and "Page N of M" lines appear
  inside some quotations.
- The first search in a clause category takes several seconds longer than in v5, because
  passages are also searched point by point (9.6 seconds against 4.5 on one cloud
  machine); a repeat still takes under a second.
- Agreements published as PDF are read from the PDF's text layer. Words the PDF
  itself splits ("agre ement") stay split, tables and signature blocks become loose
  lines, and a scanned PDF cannot be read at all, since there is no OCR.
- About 4 in 10 SEC exhibits are partly redacted, so commercial terms such as prices
  and caps are often missing from otherwise complete clauses.
- The 30-executed-agreement/15-independent-cluster gate has not been established.
- Counts in `corpus/coverage.json` are deterministic search candidates, not
  lawyer-confirmed clauses or evidence of representativeness.
- Candidate search matches words, not meaning: BM25 within the category, plus a list of
  legal synonyms applied to each point in the position, plus heading, agreement-type,
  governing-law and execution-status signals. It cannot tell a clause that grants a point
  from one that refuses it ("cost of recreating lost data" is found whether it is
  recoverable or excluded). A colloquial instruction whose words are not in the list is
  searched by its plain words, which is weak; ask for legal wordings from the model, or
  use ordinary contract terms.
- `taxonomy/legal-synonyms.v1.json` was written with an AI assistant. Terms are grouped
  because they help find passages, not because they mean the same thing in law. No lawyer
  has reviewed it.
- A position is split into points by punctuation and a few joining words. A long sentence
  without them stays one point, and only the first eight points are searched separately.
- The automatic search check (`eval/retrieval/`) uses text patterns, was written by the
  same assistant as the search, and was looked at while the search was being adjusted.
- `--suggest-wordings` has been tested with simulated model replies only, not yet with a
  live model.
- The automated model step tolerates imperfect copying: when a model changes spacing,
  case, or elides the middle of a passage, the verifier shows the continuous stored
  text the copy points to and adds a caveat. That text is always genuine source text,
  but it may be longer than, or not quite, the passage the analysis discusses.
- A quotation is widened to whole sentences by rule. A sentence boundary is a full
  stop followed by a capital letter, so an abbreviation the rule does not know can
  end a quotation early, and a sentence longer than about 800 characters on either
  side is cut at a semicolon or left as copied, with a caveat. In filings whose text
  ran together, a "sentence" can include a page number or a footer.
- Words a model puts in quotation marks inside its own analysis ("the clause says
  ...") are not checked against the source; only the displayed quotation is. Web
  addresses in a model's text become links in the Markdown report.
- A stored passage can span several headings. The section label shown for a quotation
  is the nearest heading above it inside that passage, found by pattern matching; it
  can be missing or wrong where the source's headings are irregular. A later piece of
  a long section is labelled "not identified" unless it starts within 7,000
  characters of the section's heading.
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
- The showcase demo is one live model run on an indicative clause. It is not a market
  survey, benchmark, or enforceability analysis, and one run says nothing about how
  often a model's reply passes the checks.
- No held-out performance percentage exists. Provenance-cluster assignments and lawyer
  labels are not ready for a valid final test.
- Codex and Claude skill folders install from one source, but cross-platform output
  consistency has not been tested. ChatGPT environments may not expose the local CLI.
- ClauseMap is not legal advice, an AI lawyer, a contract-lifecycle system, or a
  substitute for review of the full agreement, facts, instructions, and law.
