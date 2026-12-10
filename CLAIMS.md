# ClauseMap verified claims

Last verified: 2026-11-29

Each statement below can be checked against the repository. ClauseMap grew out of an
earlier project, DealBrief; its archived material is in `docs/archive/`.

## Completed and inspectable

- A versioned, extensible taxonomy of 18 baseline commercial clause categories, with
  neutral definitions and boundary guidance (`taxonomy/clause-categories.v1.json`).
- A source registry of 187 public-source records (`corpus/manifest.csv`): 156 documents
  collected (125 SEC EDGAR exhibits and 31 standard online terms), 31 collection or
  extraction failures recorded, and no records left unattempted.
- The 156 collected documents ship in `corpus/documents/`, with source URL, filing
  metadata and SHA-256 hashes recorded in the manifest.
- `clausemap build` produces a deterministic local index of 7,609 heading-aware source
  spans. Each span carries canonical offsets, document and text hashes, and an
  extraction-pipeline version.
- The corpus audit identifies four duplicate relationships and assigns 152 provisional
  provenance clusters without deleting source files.
- Automated screening flags 65 potential executed, non-template, non-duplicate
  agreements across 65 provisional clusters. This is a review queue, not a legal
  validation.
- All 18 categories return machine-generated search candidates; these are not
  lawyer-validated clause classifications.
- Input accepts pasted text, UTF-8 text files, `.docx` and clean text-based PDFs.
  Scanned-document OCR (optical character recognition) is unsupported.
- The deterministic finalizer inserts exact quotations from stored span offsets,
  rejects unknown spans or invalid offsets, and exports a Markdown recommendation, a
  structured recommendation, sources, a review log and a mechanical diff.
- One canonical `SKILL.md` workflow installs through thin Codex and Claude adapters.
- A reproducible, non-confidential demo using clearly identified standard online terms.
- 50 automated tests pass (`python -m unittest discover -s tests`), including JSON
  Schema validation of the demo, the taxonomy, all 18 development cases and their
  draft labels.
- An 18-case development packet, one machine-selected case per category across 16
  distinct source documents, prepared for lawyer review.

## Not yet claimable

- No lawyer-validated retrieval accuracy, top-three usefulness, citation accuracy or
  time saving has been measured.
- A lawyer has not yet confirmed that at least 30 agreements are executed,
  non-template, independently sourced and sufficiently complete.
- The corpus is not shown to be representative of any market, industry, governing
  law or bargaining position.
- Runtime performance and output consistency in ChatGPT, Claude or other platforms
  have not been tested.
- ClauseMap is not production-ready and does not replace legal review.
