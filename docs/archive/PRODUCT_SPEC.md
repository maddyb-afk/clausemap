# ClauseMap V1 product specification

Status: implementation specification  
Last updated: 2026-09-20

## Purpose

ClauseMap helps a transactional lawyer find source-verifiable clauses in comparable
public agreements and adapt a selected precedent to a confirmed client position. It
is a precedent-assisted negotiation workflow, not a general contract summarizer and
not autonomous legal advice.

The V1 user is a transactional lawyer or in-house counsel reviewing a commercial
agreement under time pressure. Every substantive recommendation must remain traceable
to an exact passage in an identified public source.

## Clause-taxonomy coverage

ClauseMap's retrieval core must retain and retrieve all 18 baseline clause categories:
parties, term, renewal, termination, fees/payment, warranties, disclaimers, limitation
of liability, indemnification, intellectual-property ownership, licences,
confidentiality, data/privacy, assignment, governing law, dispute resolution, force
majeure, and modification/amendment.

The taxonomy is open and versioned. The 18 categories are a baseline, not a ceiling.
A newly identified category may be added with a stable ID, legal-function definition,
boundary guidance, structured attributes, provenance, review status, and taxonomy
version. Existing source-span labels and evaluation results retain the taxonomy version
under which they were produced. Categories are multi-label where one passage performs
more than one independently supported legal function.

All registered categories are first-class retrieval targets. ClauseMap does not
privilege termination, limitation of liability, or any other category in its storage,
retrieval, playbook, demonstration, or evaluation architecture.

## Corpus viability and category coverage

ClauseMap is not restricted to one agreement type or one clause-family wedge. The
minimum corpus gate remains 30 executed, non-template commercial agreements from at
least 15 independent provenance clusters. That overall minimum does not establish
that every clause category is well supported.

Completeness and support are reported separately for every registered category. A
document contributes to a category only when the relevant clause and every material
definition, schedule, exhibit, or cross-reference needed to interpret that clause are
available. An unrelated missing attachment does not exclude the document from other
categories. A redaction or omission excludes it only from a category for which the
missing material is necessary.

ClauseMap must show per-category document and provenance-cluster counts and abstain
where a category lacks sufficiently comparable evidence. It must not use strength in
one category to imply strength in another.

Standard online terms remain a separate document class. Clickwrap terms are eligible
only when the input is also a clickwrap agreement, and must never be presented as
executed negotiated agreements. User permission alone cannot override that
comparability gate.

## Supported inputs

- `.docx`;
- clean, text-based `.pdf`;
- `.txt`; and
- pasted text.

Scanned-document OCR is out of scope. User documents are confidential inputs: they
must not be copied into the public corpus, committed, or included in telemetry or
ordinary logs. Temporary parsed files must be created in an isolated temporary
directory and removed at the end of a run.

## Required workflow

### 1. Matter intake

Collect or infer, then obtain user confirmation of:

- agreement type;
- parties and both parties' commercial roles;
- industry and transaction/business model;
- formation/document class, including whether the input is clickwrap, another standard
  form, an executed negotiated agreement, a template, or an amendment;
- relative bargaining context, confirmed rather than inferred solely from party size;
- represented party and commercial role;
- governing law;
- any registered clause category;
- preferred outcome and acceptable fallback; and
- whether standard terms are acceptable or only executed agreements may be used.

An inference from the uploaded text is an assumption, not a client instruction.

### 2. Contract processing

Extract the parties and roles, agreement type, governing law, defined terms, selected
clause boundaries, incorporated schedules, visible amendments, and uncertainties.
Preserve page/section information where the source format permits it. If the file is
scanned, truncated, or structurally unreliable, stop or continue with a prominent
limitation as appropriate.

### 3. Clause profiling and issue-level orientation

Represent the selected clause using the versioned taxonomy under `taxonomy/`. Every
baseline and extension category describes legal function neutrally. Client preferences
belong in a separate playbook under `playbooks/`.

Orientation is assessed for each material component, not forced into one overall
label. Each component must be labelled `favours_represented_party`,
`favours_counterparty`, `mutual`, `mixed`, or `unclear`, with its textual basis and
alignment to the confirmed position. Model-generated orientation remains provisional
until included in and reviewed through the lawyer-review dataset.

### 4. Retrieval

First determine which documents are eligible comparators; only then retrieve and rank
clause passages. Apply, in order:

1. formation/document class, with clickwrap matched only to clickwrap;
2. agreement type and subtype;
3. parties and commercial roles;
4. industry and transaction/business model;
5. relative bargaining context;
6. clause family;
7. governing law;
8. commercial context and drafting date; and
9. execution status and provenance.

Semantic or keyword similarity operates inside that eligible comparator set; it does
not cure a mismatch in contract class, transaction context, or bargaining posture.

V1 begins with audited metadata filters and deterministic full-text search. Semantic
retrieval or model reranking may be added only after a documented evaluation shows a
material improvement.

Each result must contain exact clause text, document identity, section, public URL,
source date, relevant metadata, retrieval rationale, and review status. ClauseMap may
return: **No sufficiently comparable precedent was found.**

Retrieval is available for every registered category. A playbook is supplied or
confirmed for the selected issue at matter intake; ClauseMap must not invent a
preferred negotiating position merely because a category-specific example is absent.

### 5. Recommendation card

For the selected issue, produce:

1. current provision summary;
2. confirmed client position;
3. up to three ranked precedents, with exact text, agreement/parties, section, date,
   governing law, source, comparability, material differences, and caveats;
4. preferred, moderate-fallback, and minimal-amendment drafting alternatives; and
5. human-review flags.

Do not call a result “market standard.” Separate source text, factual extraction,
generated analysis, and generated drafting.

### 6. Selection, adaptation, and export

After the lawyer selects a precedent, generate proposed language, a textual or
side-by-side redline, concise rationale, negotiation notes, and supporting citations.
Export:

- `recommendation.md`;
- `recommendation.json`;
- `sources.json`; and
- a review log of assumptions and unresolved issues.

## Architecture and determinism boundary

The core is platform-neutral and exposes versioned JSON-schema interfaces through a
documented command-line interface in V1. Deterministic evidence functions ingest and
normalize documents, hash files, resolve recorded metadata, apply explicit filters,
search indexed text, retrieve source spans, verify quotations, assemble evidence
packages, validate schemas, and mechanically diff supplied original and revised text.

A host model performs legal-analysis functions such as clause profiling, defined-term
identification, comparability explanations, issue-level orientation, drafting, and
negotiation rationale. Those outputs are schema-constrained and source-linked but are
neither deterministic nor legally validated. The model supplies revised language;
only the subsequent mechanical comparison is deterministic.

The shared project contains:

- audited corpus and manifest;
- taxonomy and demonstration playbook;
- evidence processing, retrieval, and schema validation;
- evaluation fixtures; and
- one canonical workflow invoked by thin platform adapters.

Codex, ChatGPT, and Claude are separate technical surfaces. Their access to the core
must be documented separately before an adapter is built or claimed to work.

V1 has no MCP server, vector database, web application, authentication, billing,
hosted collaboration, DMS integration, or graphical contract editor.

## Reliability requirements

- Never fabricate clause text, parties, sections, agreement identities, or URLs.
- Never silently promote a discovery label into audited metadata.
- Distinguish executed agreements, forms, amendments, and standard terms.
- Expose assumptions and uncertainty.
- Abstain when comparability or source evidence is insufficient.
- Keep confidential user input out of the public corpus.
- Treat the lawyer as the final decision-maker.

Every evidence span binds a unique document ID, source-file hash,
extraction-pipeline version, canonical extracted text, and stable offsets or an
equivalent stable reference. Canonical normalization is version-controlled and may
normalize Unicode, ligatures, line breaks, whitespace, and dehyphenation. A displayed
quotation is inserted from the stored span and must pass an exact-substring check
against that span's canonical text; a model may not retype or reconstruct it. Material
differences between canonical extraction and the visible source trigger human review.

## Evaluation and completion

The principal metric is the percentage of evaluated searches where a lawyer considers
at least one of the top three results genuinely useful. Supporting checks cover clause
classification, exact-source citations, unsupported citations, abstention, schema
consistency, time to useful precedent, and cross-platform consistency where both
platforms can actually be run.

No performance claim may be published until the labels and calculation are inspectable
and lawyer-validated. V1 is complete only when the ten-step acceptance journey in the
project brief can be reproduced from a fresh checkout with all tests and schema checks
passing.

Development and final evaluation sets are split by independent provenance cluster.
For each final query, the query agreement and all members of its cluster are excluded
from the candidate index and recorded. Final evaluation includes positive and negative
queries and compares ClauseMap with a defined plain keyword-search baseline. Any
post-inspection change to taxonomy, prompts, retrieval, orientation, abstention, or
evaluation is logged in `eval/CHANGELOG.md`; affected results become `tuned` until a
new untouched test set is frozen.
