# Current limitations

Last updated: 2026-11-29

- Corpus metadata is incomplete. Many execution statuses, party roles, governing laws,
  completeness judgments, and provenance clusters remain unknown or unvalidated.
- The 30-executed-agreement/15-independent-cluster gate has not been established.
- Counts in `corpus/coverage.json` are deterministic search candidates, not
  lawyer-confirmed clauses or evidence of representativeness.
- Retrieval uses metadata filters and SQLite full-text search. No evaluation yet shows
  whether semantic retrieval or reranking would improve lawyer usefulness.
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
