# ClauseMap V1 — PM review spec

Status: owner-review draft  
Last updated: 2026-09-21

## The one-sentence product

ClauseMap helps a transactional lawyer find exact clauses in comparable public
commercial agreements, understand why they may be useful, and adapt selected language
to the lawyer's confirmed negotiating position without losing the source trail.

## The problem

A lawyer negotiating a contract often knows the legal issue but lacks time to search
many public agreements for useful precedent. Ordinary search can return entire
documents, weak matches, unattributed snippets, or language from a commercially
different deal. General contract-summary tools answer a different question.

ClauseMap is designed to answer:

> What source-verifiable clauses exist in reasonably comparable public agreements,
> and how could selected language be adapted to the position I have confirmed?

## Who V1 is for

The primary user is a transactional lawyer or in-house counsel working on a commercial
agreement. The user remains responsible for legal judgment, client instructions, and
the final drafting decision.

V1 is not designed to give autonomous legal advice to consumers or non-lawyers.

## What makes ClauseMap different

ClauseMap is not primarily a contract summarizer. Its central unit is an exact source
passage with provenance:

- the public agreement it came from;
- the parties and agreement metadata, when known;
- its section or stable source location;
- the canonical extracted text and file hash;
- why it was retrieved; and
- what remains uncertain or unreviewed.

The system must be able to say that no sufficiently comparable precedent was found.
It must not call a result “market standard” simply because it appears in the corpus.

## V1 user journey

### 1. Start a matter

The lawyer supplies a `.docx`, clean text-based `.pdf`, `.txt` file, or pasted text.
The agreement is treated as confidential working input and is not added to the public
corpus.

### 2. Confirm the instructions

ClauseMap asks the lawyer to confirm:

- agreement type;
- represented party and commercial role;
- governing law, if relevant or known;
- clause category or issue being negotiated;
- preferred outcome;
- acceptable fallback; and
- whether standard online terms may be considered or only executed agreements.

ClauseMap may suggest answers from the uploaded agreement, but an inference is not
treated as a client instruction.

### 3. Find the relevant current language

ClauseMap identifies the selected provision, related definitions and cross-references,
visible amendments, and missing or uncertain material. It shows the lawyer what text
the subsequent analysis is based on.

### 4. Retrieve public precedent clauses

The lawyer may choose any registered clause category. ClauseMap first uses explicit
metadata and text search to find source passages. Agreement type, party roles,
transaction context, governing law, date, and document status help rank results; they
do not restrict the product to one kind of contract.

ClauseMap returns up to three useful results when supported, or abstains.

### 5. Inspect a recommendation card

Each result shows:

- the exact retrieved clause text;
- agreement identity, parties, section, date, and source link;
- why the result may be comparable;
- material differences from the user's situation;
- issue-by-issue orientation rather than a simplistic overall label;
- confidence, review status, and caveats; and
- relevant definitions, redactions, or missing context.

Exact source language is visually and structurally separated from model-generated
analysis.

### 6. Select and adapt

The lawyer selects a precedent and gives instructions. ClauseMap proposes preferred,
moderate-fallback, or minimal-amendment language as appropriate. Generated language is
identified as drafting, not quoted precedent.

### 7. Compare and export

ClauseMap mechanically compares the supplied original and proposed revision, then
exports a readable report, structured data, sources, assumptions, and unresolved
review flags.

## Clause coverage

The first taxonomy contains 18 equal, first-class categories:

1. parties;
2. term;
3. renewal;
4. termination;
5. fees and payment;
6. warranties;
7. disclaimers;
8. limitation of liability;
9. indemnification;
10. intellectual-property ownership;
11. licences;
12. confidentiality;
13. data and privacy;
14. assignment;
15. governing law;
16. dispute resolution;
17. force majeure; and
18. modification and amendment.

These 18 categories are a baseline, not a ceiling. New categories may be added through
a versioned process. No category receives priority in the architecture, playbooks,
demo, or evaluation.

## Corpus strategy

The target is roughly 150 public agreements spanning varied commercial agreement
types and industries. Public availability alone does not establish document quality,
comparability, execution status, or republication rights.

The corpus therefore distinguishes:

- executed negotiated agreements;
- SEC or equivalent filing exhibits;
- standard online terms;
- templates or model forms;
- amendments; and
- other instruments.

The five original collection labels are retained only as discovery history. They are
not trusted agreement categories. ClauseMap will use audited agreement metadata and
category-level support rather than pretending that every document supports every
query.

Full third-party contract text remains local, reproducible working data and is not
intended for bulk publication in the GitHub repository. The public repository should
contain source URLs, hashes, metadata, scripts, limited demonstration quotations, and
instructions to reproduce permitted collection.

## What is deterministic and what uses a model

The evidence layer performs repeatable operations:

- normalize and hash source text;
- create stable source passages;
- apply explicit filters and text search;
- retrieve stored passages by ID;
- verify that a displayed quotation is an exact substring of the stored passage;
- validate structured files; and
- mechanically compare original and revised text.

A host AI model performs judgment-dependent work:

- identify and profile a clause;
- identify important definitions;
- explain comparability;
- assess the orientation of each material issue;
- draft alternatives; and
- prepare negotiation rationale.

Model outputs are provisional, source-linked, and subject to lawyer review. They are
not described as deterministic or legally validated.

## Cross-platform design

The corpus, schemas, taxonomy, retrieval tools, and evaluation fixtures are shared.
Codex, ChatGPT, and Claude use thin, separately documented access layers; they do not
contain divergent legal workflows.

Support will be claimed only for a platform that has actually been tested. An adapter
plus manual instructions is not presented as tested parity.

## V1 scope

V1 includes:

- local processing of `.docx`, clean text-based `.pdf`, `.txt`, and pasted text;
- a public-contract corpus with provenance and quality metadata;
- all-category clause candidate retrieval;
- exact stored source passages and quote verification;
- matter intake and assumption confirmation;
- recommendation cards and source-grounded drafting;
- a mechanical textual comparison;
- Markdown and JSON outputs; and
- a reproducible non-confidential demonstration.

V1 excludes:

- scanned-document OCR;
- a web application or graphical contract editor;
- a vector database unless evaluation later justifies it;
- enterprise login, billing, collaboration, or DMS integrations;
- a hosted repository for confidential contracts; and
- claims of comprehensive market coverage or autonomous legal advice.

## Success criteria

A fresh user should be able to:

1. install or activate ClauseMap using documented instructions;
2. supply a non-confidential sample commercial agreement;
3. confirm the represented party and negotiating position;
4. select any supported clause category;
5. receive source-verifiable precedent passages or an honest abstention;
6. understand why each result was returned and what differs;
7. select a precedent;
8. generate proposed language and negotiation notes;
9. inspect every source and material assumption; and
10. reproduce the demonstration from a fresh checkout.

The principal future evaluation metric is the percentage of reviewed searches where
a lawyer considers at least one of the top three results genuinely useful. No
percentage will be published until the labels and calculation are inspectable and
lawyer-validated.

## Current build status

Completed or present:

- a 187-source registry and 156 locally collected documents;
- an initial corpus audit and machine-readable manifest;
- provisional deduplication and 152 machine-assigned provenance clusters;
- verified-download caching, rate control, retries, and hash checks for SEC access;
- a versioned, extensible 18-category taxonomy;
- current SEC access-policy documentation;
- deterministic HTML cleaning and manifest checks;
- canonical-text and source-span code; and
- a tested local full-text retrieval and exact-evidence implementation;
- confidential input preparation for pasted text, `.txt`, `.docx`, and clean PDFs;
- deterministic citation verification and recommendation export; and
- a complete, non-confidential illustrative demo.

Still provisional or incomplete:

- document-level execution status, party roles, and provenance clusters;
- category-by-category completeness review;
- development and genuinely held-out lawyer-labelled evaluation sets;
- cross-platform runtime testing; and
- lawyer validation of demo analysis, playbooks, and evaluation labels.

## Product risks and controls

| Risk | V1 control |
| --- | --- |
| Fabricated source language | Quotes are inserted from stored passages and checked exactly. |
| Weakly comparable precedent | Expose metadata, comparability reasons, differences, and abstention. |
| Misleading corpus labels | Keep machine candidates provisional until human review. |
| False “market” claims | Prohibit market-standard claims and publish category coverage. |
| Confidentiality breach | Keep user contracts temporary and outside corpus and routine logs. |
| Copyright or redistribution concern | Keep full source text out of Git pending legal review. |
| Evaluation leakage | Split final tests by independent provenance cluster. |
| Overbuilt V1 | Start with local CLI and ordinary search; add infrastructure only on evidence. |

## Owner decisions now settled

The owner confirmed on 2026-09-20 that:

1. **Repository naming:** ClauseMap is the definitive public product name; DealBrief is
   historical foundation only.
2. **Permitted quotations:** Demonstrations use only the passage needed to evidence a
   result. There is no unsupported universal word-count rule.
3. **Corpus publication:** Publication is source-specific. Manifests, hashes, source
   links, and limited excerpts are the default; SEC EDGAR content and other expressly
   reusable material may support selected frozen fixtures where useful.
4. **Initial lawyer review sample:** The project has prepared an explicitly unvalidated
   18-case development packet spanning every baseline category and 16 distinct source
   documents. Lawyer confirmation is the next step; sampling creates no category
   priority.
5. **Playbook ownership:** Demonstration playbooks remain fictional and unvalidated
   unless a lawyer expressly approves them.

The remaining owner/legal decision before public claims is which statements may appear
on a resume after the reproducible demo and lawyer-review evidence can be inspected.

## Suggested review method

Read the document in this order:

1. the one-sentence product and V1 user journey;
2. clause coverage and corpus strategy;
3. V1 scope and success criteria;
4. current build status; and
5. the six owner decisions.

Mark anything that is wrong, missing, too broad, or too narrow. Technical implementation
details can then be aligned to the corrected product decisions without reopening the
whole concept.
