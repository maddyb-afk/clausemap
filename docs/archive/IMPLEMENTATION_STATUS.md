# ClauseMap implementation status

Last updated: 2026-09-21

## Settled product invariants

- ClauseMap is a precedent-assisted workflow for commercial agreements, not a generic
  summarizer or autonomous legal adviser.
- All 18 baseline clause categories are equal first-class retrieval targets.
- The taxonomy is versioned and extensible; 18 is not a ceiling.
- No agreement type or clause category receives implementation, playbook, demo, or
  evaluation priority.
- Agreement type, roles, industry, law, and context are comparability/ranking signals.
- Exact source text and generated analysis/drafting remain separate.
- Every quotation must be inserted from a stored canonical span and verified against it.
- Complete third-party agreement text remains Git-ignored local working data.
- ClauseMap is the definitive public product name; DealBrief is historical foundation.
- Publication treatment is source-specific rather than based only on public access.
- Demonstration playbooks remain fictional until expressly lawyer-approved.
- User-uploaded agreements never enter the public corpus.
- SEC collection uses the controls in `docs/DATA_ACCESS.md`; the official policy must
  be rechecked before each material future run.

## Current corpus checkpoint

- Registry: 187 sources.
- Local documents: 156 (31 standard online terms and 125 SEC exhibits).
- Recorded failures: 31.
- Not attempted: 0.
- Provisional provenance clusters: 152, including four detected duplicate
  relationships.
- Machine-screened potential overall-gate candidates: 65 documents across 65
  provisional clusters; lawyer validation remains outstanding.
- Existing discovery labels are not audited agreement classifications.
- Provenance clusters and lawyer validation remain incomplete.

## Completed deterministic evidence checkpoint

The local evidence core now provides:

1. canonical-text normalization under `clausemap-canonical-v1`;
2. 7,609 heading-aware source spans across 156 local documents;
3. document ID, source hash, canonical hash, exact offsets, and stored source text;
4. candidate indexing and coverage for all 18 registered categories;
5. SQLite full-text retrieval with explicit metadata filters;
6. span lookup, neighboring-context evidence packages, and exact quote verification;
7. mechanical text diff; and
8. versioned source-span, search-result, and evidence-package JSON schemas.

Automated category tags are search candidates, not legal labels. They must be marked
`machine_candidate_unvalidated` until lawyer-reviewed.

The category report is `corpus/coverage.json`; its counts are candidate counts only.
Full canonical text, spans, and the SQLite database remain Git-ignored working data.

## Completed category-generic vertical slice

The repository now also provides:

1. in-memory pasted-text input plus `.txt`, `.docx`, and clean text-PDF extraction;
2. explicit matter-intake confirmation fields and category-generic clause candidates;
3. a schema-constrained provisional model-analysis boundary;
4. deterministic quotation insertion from stored span IDs and offsets;
5. rejection of unsupported citations and incomplete intake;
6. Markdown/JSON recommendation, sources, review-log, and diff exports;
7. one canonical Agent Skill installed through thin Codex and Claude adapters; and
8. a reproducible fictional assignment demo using clearly labelled standard terms.

The demo category is illustrative only. Claude, ordinary ChatGPT, and Astra for Law
runtime parity remain untested and unclaimed.

## Completed development-review packet

The category-generic evaluation schemas, leakage checks, abstention behavior, baseline
comparison fields, metric calculator, and lawyer instructions are complete. SEC access
safeguards are implemented and the corpus has reached the approximate 150-document
target. Eighteen machine-draft development cases now cover all 18 baseline categories
using 16 distinct source documents. Their schemas validate, but no case is frozen and
no legal label has been validated.

## Next implementation step

Route `eval/DEVELOPMENT_SAMPLE.md` and the corresponding source passages through the
lawyer procedure in `docs/LAWYER_VALIDATION_GUIDE.md`. Replace weak cases, confirm
matter context and provenance clusters, and freeze accepted development cases. Use
those cases to diagnose retrieval behavior before constructing a separate
cluster-held-out final set. Do not publish a performance percentage before lawyer
validation.

## Resume instructions

From the repository root:

```bash
python -m unittest discover -s tests -v
python scripts/build_corpus_manifest.py
PYTHONPATH=src python scripts/clausemap.py build
```

Then inspect the active plan and this file. Do not run network collection merely to
recreate existing local data. Update this file after each completed implementation
step and record known failures before ending a task.
