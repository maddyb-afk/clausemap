# Changelog

Each version is a tag in this repository (`git checkout v1`, `v2`, ...). Dates are
when the work was finished. What is and is not verified at each point is recorded in
[CLAIMS.md](CLAIMS.md).

## v6.1 — 2026-12-29 — Three more worked examples

The search, the corpus and the checks are unchanged.

- **Three more examples that open in a browser.** `example/` now holds four pages:
  limitation of liability (as before), indemnification in a software license,
  termination of a services agreement, and data protection in a services agreement.
  Each page links to the others. Each has its own folder in `demo/` with the clause,
  the model's reply and the finished report.
- The three new runs were made on 2026-12-29 with Claude Fable 5.2 through the paste-in
  route. Each folder's README says how, including what the model did not read in full.
- `scripts/build_example_page.py` builds every page; the automated check on GitHub
  rebuilds all four reports and all four pages and compares them with the saved ones.

Not done: no lawyer has reviewed any of the four analyses.

- **Added after the tag, the same day:** the four example pages are now served at
  <https://maddyb-afk.github.io/clausemap/> by GitHub Pages. A new workflow,
  `.github/workflows/pages.yml`, publishes the `example/` folder and nothing else
  whenever it changes on `main`.
- **Added the next day:** every example page now has a row of buttons at the top, one
  per example, on every view. Before, the links to the other three were a line of
  small print under the first button, below the first screen on a phone.

## v6 — 2026-12-27 — Search point by point, and an example anyone can open

The corpus is unchanged. This version changes how candidates are found.

- **Each point is searched separately.** A client's position usually makes several
  points. One score for all of them favoured passages that touched a little of
  everything. The position is now split into its points, each is searched on its own, and
  places in the list are shared between them. Each candidate says which points it appears
  to address, and the workbench shows how many passages were found for each.
- **Legal synonyms.** `taxonomy/legal-synonyms.v1.json` lists different ways contracts
  say the same thing, across the clause categories. Words for one concept count as one,
  and score higher when they sit close together. The lack of this is why v5's worked
  example reported no support for treating data restoration costs as direct loss when
  the library held some.
- **The model reads 24 passages, not 12**, and is told which points to cover.
- **Optional wordings from a model.** `--suggest-wordings`, or the tick-box in the
  workbench, asks the connected model how contracts phrase each point. It is sent what
  the client wants, not the clause. If it fails, the local search runs as usual.
- **An example that needs no installation.** `example/index.html` is the workbench with
  one finished run saved inside it, built by `scripts/build_example_page.py`.
- **The clause comes back redlined.** The report now opens with the clause marked up,
  and the written report shows it too. Sub-clauses are paired before they are compared, and
  a word or two left between changes is taken into them, so it reads like a lawyer's
  markup and not a word-by-word comparison (`src/clausemap/redline.py`).
- **A shorter form.** The workbench no longer asks which precedents count, or for extra
  search terms. It uses everything but recorded duplicates, and each passage says whether
  it appears executed. The command line keeps both options.
- **A new worked example.** The limitation-of-liability demo was run again, now under New
  York law and drafted as targeted edits.
- Page numbers and footnote marks picked up from filings no longer show in titles.
- **A repeatable search check.** `scripts/check_retrieval.py` compares versions on seven
  clause types, each instructed in two wordings. See `eval/retrieval/README.md`.
- The command line's summary now names the section a quotation is from, not the one its
  passage opens with.

Not done in this version: no lawyer has reviewed the corpus, the synonym list or the
search results. The review sheet in `eval/review/` still holds v5's search results, so
completing it will measure v5; it should be regenerated to measure v6.

## v5 — 2026-12-11 — A corpus three times the size, with every opening read

The corpus is now 2,868 agreements filed with the SEC (925 before), and the opening
of every one was read before it was let in. With the 31 online terms and 9 SEBI
agreements kept on the maintainer's computer, the local corpus is 2,908 documents.

- **The new agreements, checked.** The deeper SEC search of 2026-12-10 and 11 found
  2,201 new candidates. The opening of each was read. 2,002 are now in the corpus;
  119 were rejected on reading, 70 by the automatic screens, and 10 could not be
  turned into text. The 21 documents that earlier versions had rejected, and which
  that run had let back in, stay rejected.
- **The existing agreements, re-read.** All 925 were read the same way. 59 were
  removed as misfiled or not whole agreements: letters by which an investment bank
  agrees its fee with a blank-cheque company (filed as "marketing agreements"),
  agreements for marketing an investment trust's shares, crypto trading terms and a
  receivables securitisation filed as equipment purchases, capital maintenance and
  fund warehousing agreements filed as logistics, employee undertakings filed as
  confidentiality agreements, and amendments, order forms, schedules and term
  sheets. 23 more were moved to the agreement type they are.
- **Nothing is removed silently.** Each decision taken on reading is a row in
  `corpus/reviewed_decisions.csv` with its reason, date and who read it, and shows
  in `corpus/sec_candidates.csv` as a rejection beginning "reviewed". Deleting a row
  and rebuilding puts the document back. The reading was done by an AI assistant
  for the maintainer; it is not a lawyer's review.
- **Four new automatic screens**, for kinds of document the reading kept finding:
  "dealer" and "sales agency" agreements that sell securities, capital maintenance
  agreements, tax agreements between affiliates, and licences granted to settle a
  lawsuit.
- **More law outside the United States.** 130 agreements now name English, Welsh or
  UK law (22 before), 66 Hong Kong (13), 54 Singapore (10), 22 Australian (1) and 11
  Indian (1).
- **Signed agreements are recognised.** A filed copy shows a signature as "/s/"
  before the name. Execution status now reads it: 2,538 agreements are recorded as
  appearing executed and 239 as unknown, where more than a third of the old corpus
  was unknown.
- **Quotations are whole sentences.** A model often copies only the operative words.
  "be liable" is now shown as the sentence it sits in ("shall not be liable ..."),
  and "$2" as "$2 million". A sentence too long to show whole is cut at a semicolon
  and flagged.
- **The offsets route is as protected as the workbench.** `clausemap finalize`, which
  takes quotation positions directly, now applies the same rules: no cut words or
  numbers, a minimum length, whole sentences, and nothing printed from fields it
  does not recognise.
- **Section labels are honest about what they know.** A later piece of a long
  section is labelled "not identified" unless the section's heading is near; in v4
  it was given a heading that was often far above and wrong.
- **Clearer messages.** When a proposed revision is withheld the report says which
  thing went wrong (no precedent named, a passage the model never cited, a discarded
  precedent, or none verified). A file that is not text is refused instead of being
  analysed as a clause. A missing or unreadable file gives an error, not a Python
  traceback. Report headings name the filing company.
- **The README's worked example is a real run.** It is the live model run of
  2026-12-11, saved with the model's unedited reply, and rebuilt character for
  character by the repository's automated check.
- **Slower first search.** With three times the text, the first search in a clause
  category takes 3 to 9 seconds on a laptop (0.5 to 2 before); repeats stay under a
  second. Building the index takes about a minute.

Not done in this version: about a quarter of the agreements have text that ran
together into very long paragraphs when the filing was converted, which costs them
their section labels; words a model quotes inside its own analysis are still not
checked; and no lawyer has yet reviewed the corpus or the search results. See
[docs/LIMITATIONS.md](docs/LIMITATIONS.md).

## v4 — 2026-12-11 — Indian sources, a foreign-law search and a live model run

The corpus is the v3 corpus, less two investor presentations found in review, plus
nine SEBI agreements: 965 documents. The deeper SEC
search below was run on 2026-12-10 and 11 and found 2,201 new candidate agreements,
178 of them through the governing-law search. They are kept on the maintainer's
computer and are not in this version, because they have not been checked yet.

- **SEBI (India).** SEBI's website was checked as a source. It holds prospectuses and
  circulars, not companies' contracts, so the only agreements on it are the standard
  forms SEBI prescribes. A new collector searches its circulars and keeps the nine
  that set out a whole agreement: seven listing agreements, a share-transfer-agent
  tripartite agreement and the depository account terms. They carry a new practice
  area, capital markets, so they are never presented as commercial precedent. Their
  text stays on the local computer, because SEBI asks for permission before its
  material is reproduced.
- **Not collected, on purpose.** The contracts Indian companies must show investors
  when going public are on the companies' own websites behind a click-through
  disclaimer that forbids copying. They were left alone.
- **Reading PDFs.** Sources outside the United States publish agreements as PDF. The
  collector now turns a PDF's lines of print back into paragraphs and drops a
  regulator's covering letter, so the document starts at the agreement. Scanned
  PDFs are refused; there is no OCR.
- **SEC search by governing law.** The search can look specifically for agreements
  under Indian, English, Singapore, Hong Kong or Australian law, including the
  annual-report exhibits foreign companies use, and keeps an exhibit only if its own
  governing-law clause names that law.
- **A deeper SEC search.** Filings back to 2010 (2018 before), up to 400 agreements a
  type (150 before), up to 200 corporate transactions (80 before), and
  confidentiality agreements from tender-offer filings.
- **Governing law named by adjective.** "Governed by English law" is now read, which
  gave six existing agreements a governing law.
- **Only SEC agreement texts are published.** Each source's reuse terms are recorded
  in `docs/DATA_ACCESS.md`. The SEC says filed content is free to reuse, so those
  texts are in the repository, each linked to its filing. The 31 online terms (each
  company's own copyrighted page) and the SEBI texts are listed by link and kept on
  the maintainer's computer. The published history has the online terms removed from
  every version; the maintainer's working copy keeps them, and a guard refuses any
  push of it.
- **Slow SEC responses are retried.** A search page that timed out ended the search
  for that agreement type. Timeouts are now retried with a pause, and a search page
  that still fails ends only that one query. When the SEC stops answering, each
  search process waits a minute, then longer, instead of failing request after
  request.
- **One-click analysis run live for the first time.** With the Claude command-line
  tool signed in, the workbench's Analyse button produced a report whose three
  quotations all matched their sources exactly. A reply the checks reject is now
  kept in the run folder with the reason, instead of disappearing when the retry
  succeeds.
- **More searches side by side.** The run uses six search processes instead of
  three, each taking the next agreement type nobody has started, and still stays
  under the SEC's limit of ten requests a second in total.

- **Checked before publication.** Eight independent automated reviews looked at the
  code, security, collection scripts, README, workbench, documents, corpus and the
  quotation guarantee. The fixes, from escaping model text in the Markdown report to
  refusing copies that change a word, are listed in CLAIMS.md under "Pre-publication
  review".
- **Earlier rejections are kept.** Merging the search results again let back in 19
  documents that v3 had rejected, because their text had since been deleted. A
  rejection now stays recorded. None of the 19 reached this version's corpus.

## v3 — 2026-12-10 — A larger, cleaner, labelled corpus

The corpus grew from 156 to 958 public agreements, and every one is screened and
labelled.

- **Six times the agreements.** The SEC search covers 13 kinds of agreement (4
  before): licences, distribution, supply, corporate transactions, services, SaaS
  and data, research collaborations, marketing, logistics, energy and construction,
  confidentiality, brand and franchise, and equipment. It found 1,523 candidate
  exhibits; 927 are in the corpus, with the 31 published online terms.
- **Screened by what each document says it is.** A search hit only shows that an
  agreement is mentioned somewhere in a filing. Each exhibit is now read at its
  opening lines and kept only if it names itself as a complete agreement of the
  type searched for. This removed 596 candidates: amendments, terminations, side
  letters, statements of work, and unrelated filings such as loan agreements, offer
  letters and press releases. Every rejection is recorded with its reason, and 79
  agreements filed under the wrong type were moved to the right one. The same
  screen removed 29 of the 156 agreements in v2.
- **Complete text.** The text extractor missed paragraphs in a page layout used by
  many filings. It dropped 243 downloads entirely and left 133 stored documents,
  five of them from v2, with more than a tenth of their text missing. All were
  re-read from the saved downloads.
- **Labels on every agreement.** Practice area (commercial or corporate), agreement
  type taken from the document's own title, and governing law, now found for 78% of
  agreements (the earlier detector found it for about a third).
- **Search stays fast.** The first search in a clause category takes 0.5 to 2
  seconds on the larger corpus and a repeat under 0.2 seconds.
- **Lawyer review sheet.** It grades the search the product actually uses, and was
  regenerated on the new corpus. It has not been answered yet.
- **Repeatable.** `scripts/run_sec_expansion.sh` runs the whole expansion, and
  everything after the search can be redone from the saved downloads without
  contacting the SEC.
- **Tests.** 117 automated tests (101 at v2).

Not yet done at v3: no lawyer has reviewed the search results or the screens, the
Claude API and Claude Code routes have still not been run against a live model, and
the corpus is almost entirely US filings.

## v2 — 2026-12-10 — From a clause to a verified report

The first version that works end to end.

- **One-step run.** `clausemap run` takes a clause and the client's confirmed position
  and produces a verified report. `clausemap serve` does the same in a local web page.
- **Clause-aware search.** The clause and position can be given in plain language. The
  search ranks every stored passage in the clause category, applies the precedent
  policy as a hard gate, limits how much one source can contribute, and says why each
  candidate surfaced and what to be wary of.
- **Automated analysis with checked quotations.** The model names a passage and copies
  the words it relies on. Code finds those words in the stored source and prints the
  stored text instead. A precedent whose words cannot be found is dropped and flagged.
- **Long agreements.** A clause is selected as its whole numbered section.
- **Accurate section labels.** A quotation is labelled with the heading it sits under.
- **Tests.** 101 automated tests (61 before).

Not yet done at v2: the Claude API and Claude Code routes had not been run against a
live model, and no lawyer had reviewed the search results.

## v1 — state of 2026-11-29 — The evidence layer

The project as it stood before the end-to-end work, self-described as version 0.2.0.
Version 1 was built with OpenAI Codex; later versions were built with Claude Code.

- A corpus of 156 public agreements (125 SEC exhibits, 31 published online terms) with
  recorded sources and file hashes.
- A local index of 7,609 passages in 18 clause categories.
- Intake of a clause from pasted text, `.txt`, `.docx` or a text-based PDF.
- A finalizer that inserts quotations from stored offsets and refuses any it cannot
  verify, and exports a report, sources, a review log and a redline.
- An 18-case packet prepared for lawyer review, not yet reviewed.

Missing at v1: any way to go from a clause to a report in one step. Search required
every query word to match, and the model step was a manual hand-off.
