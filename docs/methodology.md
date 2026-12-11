# ClauseMap methodology

Last updated: 2026-09-20

## Scope

ClauseMap studies public commercial agreements across varied agreement types,
industries, roles, and source classes. It retrieves source passages for any registered
clause category and helps a lawyer adapt selected precedent to a confirmed negotiating
position. It is not limited to technology-company agreements, MSAs, or two clause
families.

Public agreements are useful reproducible evidence, but the corpus is not established
as a representative market sample. Standard online terms, executed exhibits, forms,
amendments, and other instruments remain distinct document classes.

## Provenance and corpus records

`corpus/source_registry.csv` records target first-party and official public sources.
`corpus/sources.csv` records collection attempts and failures. `corpus/manifest.csv`
provides stable document IDs and fields for agreement type, roles, execution status,
dates, law, source, versions, completeness, hashes, extraction, provenance clusters,
human review, and redistribution status. Missing facts remain `unknown`.

The five original source-category labels are discovery history, not audited agreement
types or industries. Automated document classifications are provisional until human
review. Duplicate source files are preserved; relationships are recorded in metadata.

## Collection and access

Collectors use canonical publisher pages or official filing repositories when
available. They do not bypass authentication, anti-bot controls, paywalls, CAPTCHAs,
robots restrictions, or explicit access controls. Failures are recorded instead of
silently skipped.

SEC access requirements and the policy-check dates are documented in
`docs/DATA_ACCESS.md`. Collection uses a runtime contact identity, a shared rate limit
below the SEC's ceiling, a verified download cache, retries with backoff, error logs
and post-download hash verification. Personal contact information is runtime
configuration and is never committed.

## Rights and redistribution

Public availability does not itself grant a licence to redistribute complete source
documents, so each source is treated on its own terms (see "Reuse terms by source" in
`docs/DATA_ACCESS.md`). The repository carries the full text of SEC exhibits, which
the SEC states are free to reuse, each with its filing link. Published online terms
and SEBI texts are listed by link and kept as local working data. Canonical text, span
stores and the search database are rebuilt locally and are not kept in Git.

This is a conservative product decision by the maintainer, not a legal opinion.

## Canonical text and source spans

The `clausemap-canonical-v1` pipeline applies reproducible Unicode, whitespace,
line-break, and limited dehyphenation normalization. Heading-aware segmentation creates
non-overlapping evidence spans. Each span binds:

- a unique document and span ID;
- the source-file and canonical-text SHA-256 hashes;
- extraction-pipeline version;
- stable canonical start and end offsets;
- section reference;
- exact stored text; and
- provisional category candidates and review status.

Extraction can differ from visible PDF or HTML layout. Tables, columns, footnotes,
redactions, and missing exhibits require visual review. An unrelated missing attachment
does not disqualify a document for every category; an omission does disqualify a
category when it is material to interpreting that provision.

## Taxonomy and playbooks

`taxonomy/clause-categories.v1.json` is the canonical neutral taxonomy. Its 18 baseline
categories are equal retrieval targets and the versioned extension policy permits more.
Classification follows legal function, not keyword occurrence. Important boundaries
include warranties versus disclaimers, ownership versus licences, governing law versus
dispute forum, and limitation of liability versus indemnification.

Taxonomy describes what language does. A playbook states a negotiating position. The
demonstration playbook is fictional, category-specific only for the demo, and expressly
not universal legal advice.

## Retrieval

The V1 evidence core uses SQLite full-text search and explicit metadata filters. Search
cues produce `machine_candidate_unvalidated` passages; they are not legal labels.
Agreement type, category, roles, transaction model, governing law, context, date, and
document status inform comparability. Weak or absent evidence should result in
abstention, not a claim that language is standard.

Semantic search, reranking, a vector database, and an MCP server are omitted until
evaluation demonstrates a concrete need.

## Confidential matter processing

Pasted text is processed in memory. `.txt`, `.docx`, and clean text-based `.pdf` inputs
are read locally and are not added to the public corpus or ordinary collection logs.
Scanned-document OCR is unsupported. Prepared matter files and outputs may contain
confidential text and belong in an approved Git-ignored run directory.

Platform data handling is separate from the repository code. A user must confirm that
the selected Codex, ChatGPT, Claude, or other environment is approved for the matter.

## Deterministic evidence and model analysis

Deterministic functions normalize and hash documents, create spans, filter and search,
retrieve evidence, inject exact quotations, validate references, export structured
records, and mechanically compare supplied text.

A host model may identify the current clause, profile attributes, explain
comparability, assess issue-level orientation, and propose drafting. Those outputs are
provisional and schema-constrained. For public quotations the model names a span ID
and copies the words it relies on; code finds that copy in the stored span, widens
it to whole sentences, and the finalizer inserts the stored substring and rejects
unsupported references. Generated drafting remains clearly separate from extracted source text.

## Evaluation

Development cases may change the taxonomy, prompt, filters, search, orientation, and
abstention logic. Final tests are held out by independent provenance cluster. Each
final query excludes its document and every same-cluster document, records all
exclusions, includes positive and negative cases, and compares ClauseMap against a
frozen plain keyword baseline.

The principal metric is the proportion of lawyer-reviewed searches where at least one
of the top three results is genuinely useful. Supporting metrics cover exact citations,
category correctness, issue-level orientation, unsupported citations, abstention,
schema consistency, and time to first useful precedent.

Machine-prepared labels remain `machine_draft_unvalidated`. No benchmark percentage is
reported until a lawyer validates an inspectable sample. Changes after final-test
inspection are logged and affected results become `tuned` until evaluated against a
new untouched set.
