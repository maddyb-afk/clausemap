# Corpus

`source_registry.csv` is the reproducible input list. `sources.csv` records the
latest collection attempt, including failures. `manifest.csv` is the richer ClauseMap
inventory, and `coverage.json` reports provisional all-category search candidates.
`audit_summary.json` reports machine-audited document nature, provenance-cluster, and
overall gate counts. None of these machine classifications is lawyer validation.

Do not run further SEC collection until the controls in `docs/DATA_ACCESS.md` are
implemented and the official policy is rechecked. Existing local files should not be
downloaded again unnecessarily.

The downloaded contract text is intentionally ignored by Git. The contracts
remain the property of their publishers and may change without notice. The
manifest, collection code, provenance metadata, and small quoted examples are
the project artifacts intended for publication.
