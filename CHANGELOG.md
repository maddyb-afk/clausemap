# Changelog

Each version is a tag in this repository (`git checkout v1`, `v2`, ...). Dates are
when the work was finished. What is and is not verified at each point is recorded in
[CLAIMS.md](CLAIMS.md).

## Towards v3 — in progress — A larger, labelled corpus

Work on the branch `corpus/sec-expansion`. It becomes v3 once the new agreements are
downloaded, indexed and checked.

- **Wider collection.** The SEC search covers 13 agreement types (4 before), aiming
  for up to about 1,900 exhibits. Documents that only share a title phrase with a
  commercial agreement (securities offerings, financing, fund administration,
  employment) are screened out.
- **Practice-area labels.** Every agreement carries the area it was collected under,
  currently commercial or corporate, shown beside each search result.
- **Faster search.** Identical results in about a third of the time.
- **Lawyer review sheet.** It now grades the search the product actually uses.
- **One script** (`scripts/run_sec_expansion.sh`) runs the whole expansion and can be
  re-run safely.

Not yet done: the download itself, the rebuilt index, and the lawyer review.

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

- A corpus of 156 public agreements (125 SEC exhibits, 31 published online terms) with
  recorded sources and file hashes.
- A local index of 7,609 passages in 18 clause categories.
- Intake of a clause from pasted text, `.txt`, `.docx` or a text-based PDF.
- A finalizer that inserts quotations from stored offsets and refuses any it cannot
  verify, and exports a report, sources, a review log and a redline.
- An 18-case packet prepared for lawyer review, not yet reviewed.

Missing at v1: any way to go from a clause to a report in one step. Search required
every query word to match, and the model step was a manual hand-off.
