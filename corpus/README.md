# Corpus

`categories.json` defines what is searched for: 13 kinds of agreement filed with the
SEC, published online terms, and the standard agreements SEBI (India) prescribes, each
with its search phrases, the titles that count as that kind of agreement, and its
practice area. It also lists the governing laws the SEC search can target.

`sec_candidates.csv` lists every SEC exhibit the search found, whether it was
selected or rejected, and the reason for each rejection. `reviewed_decisions.csv`
holds the decisions taken after someone read an exhibit's opening: each row either
excludes a document that is not a whole agreement of its type or re-files it under the
right type, with the reason, the date and who read it. The screening script applies
that file, so a reviewed exclusion shows in `sec_candidates.csv` as a rejection
beginning "reviewed"; nothing leaves the corpus without a recorded reason. To
overturn a decision, delete its row and run the rebuild below. `sebi_candidates.csv` does
the same for SEBI circulars. `source_registry.csv` is the
reproducible list of sources to collect. `sources.csv` records the latest collection
attempt, including failures. `manifest.csv` is the richer ClauseMap inventory (type,
practice area, governing law, execution status, duplicates). `coverage.json` reports
provisional search candidates per clause category, and `audit_summary.json` reports
machine-audited document nature, provenance-cluster and overall gate counts. None of
these machine classifications is lawyer validation.

## Rebuilding or extending it

`scripts/run_sec_expansion.sh` runs every stage: search, screening, collection,
manifest, index and reports. It asks for a contact email for the SEC and keeps it in
memory only (see `docs/DATA_ACCESS.md`; recheck the SEC policy before a new run). It
can be stopped and re-run; finished work is reused.

Raw downloads are kept, with their hashes, in the Git-ignored `cache/` folder, on the
computer that ran the search. There, the stages after the search can be repeated
without contacting the SEC. A fresh copy of the repository does not have that folder
and does not need these steps: it only needs `clausemap build`.

```
python scripts/audit_sec_candidates.py
python scripts/build_registry.py --per-category 200
python scripts/collect.py --source-kind sec_edgar --offline
python scripts/prune_documents.py
python scripts/build_corpus_manifest.py
python scripts/validate_manifest.py
clausemap build
```

## SEBI (India)

SEBI needs no identity and takes about two minutes:

```
python scripts/discover_sebi_agreements.py
python scripts/build_registry.py --per-category 200
python scripts/collect.py --source-kind regulator_web --delay 1
```

The texts land in `documents/` but are not kept in Git (see below).

## The agreement text

The cleaned text of each collected agreement is in `documents/`. It remains the
property of its authors and may differ from the live source; every file records its
source URL, filing identifiers and the SHA-256 hash of the download it was made from.

Only the SEC exhibits are kept in Git. The SEC states that public filing content is
free to access and reuse, and each file links to its filing. A party to one of these
agreements who wants its text removed need only ask.

The 31 published online terms and the 9 SEBI agreements are not in Git: the first
are each a company's own copyrighted page, and SEBI asks for permission before its
material is reproduced. They are listed, with their links, in `source_registry.csv`,
and a fresh copy of the repository builds its index from the SEC exhibits alone
until they are fetched:

```
python scripts/collect.py --source-kind canonical_web
python scripts/collect.py --source-kind regulator_web --delay 1
```

Published terms change, so a fresh fetch gets today's wording, not the wording this
corpus was built on. Nine of the 108 passages in the lawyer review sheet, and one of
the 18 development cases, come from online terms and may not resolve in a fresh copy.
The index (`clausemap.sqlite`), `canonical/` and `clause_spans.jsonl` are rebuilt
from it by `clausemap build` and are not kept in Git.
