# ClauseMap product decisions

Last updated: 2026-09-21

This log records consequential assumptions and decisions. “Provisional” decisions
remain subject to lawyer review.

## D-001 — Preserve DealBrief work; evolve the product into ClauseMap

**Status:** adopted  
**Decision:** Keep the existing collectors, provenance data, cleaned local files,
tests, and skill as historical implementation assets. Build ClauseMap on top of them
without deleting or overwriting source files. Product-facing names and workflow will
move to ClauseMap during packaging.

**Reason:** The existing work is useful ingestion infrastructure, but the new product
objective is clause retrieval and negotiation support rather than broad summarization.

## D-002 — Existing categories are discovery families, not audited truth

**Status:** adopted  
**Decision:** Retain the five source labels for traceability, but do not use them as
the final agreement taxonomy or as retrieval ground truth.

**Evidence:** The audit found termination agreements in the supply bucket, amendments
and a warrant in the sales/distribution bucket, services in the licence bucket, and
near-duplicate exhibits filed by different registrants.

## D-003 — Use a narrower V1 precedent pool than customer-side MSAs

**Status:** retracted by the Second Amendment; not implemented  
**Prior decision:** Start with licensee-side software licence agreements, limited to
termination and limitation of liability.

**Evidence:** The current local corpus contains 31 standard online terms but no
verified pool of executed customer-side MSAs. It contains 17 automatically classified
technology-licence exhibits, of which 14 are provisionally neither forms, standalone
amendments, nor duplicates. This is small but more suitable for an inspectable MVP.

**Reason for retraction:** The proposed pool has only 14 provisional non-form,
non-amendment, non-duplicate candidates. Selecting it conflicted with the later
30-agreement/15-provenance-cluster gate and changed the wedge without owner approval.

## D-004 — Keep standard terms separate

**Status:** adopted  
**Decision:** Standard online terms are a distinct document class. Search them only
when the user permits standard terms, and label them clearly in every result.

**Reason:** Public standard terms are useful drafting evidence but do not reflect the
same bargaining context as executed negotiated agreements.

## D-005 — Metadata filtering and exact text search first

**Status:** adopted  
**Decision:** Implement retrieval with audited metadata filters and deterministic
full-text search, likely SQLite FTS5 from the Python standard library. Do not add a
vector database or embedding dependency unless evaluation demonstrates a retrieval
gap and measurable improvement.

## D-006 — Local source text is working data, not repository content

**Status:** adopted; rights position requires legal review  
**Decision:** Keep complete third-party agreement text ignored by Git. Publish source
URLs, provenance, hashes, derived metadata, short quotations in demonstrations, and
reproduction tooling. Do not imply that the project relicenses filed or website text.

## D-007 — Confidential inputs remain outside the corpus

**Status:** adopted  
**Decision:** Parse uploaded agreements in isolated temporary storage, do not add them
to corpus manifests or logs, and remove temporary artifacts after output generation.
V1 is local and has no hosted persistence.

## D-008 — Taxonomy and playbook are different artifacts

**Status:** adopted  
**Decision:** Store neutral clause attributes in version-controlled YAML/JSON under
`taxonomy/`. Store negotiator preferences and escalation rules under `playbooks/`.
Every deviation label must identify the transparent playbook rule that produced it.

## D-009 — One workflow, thin platform adapters

**Status:** adopted  
**Decision:** Maintain one canonical ClauseMap workflow and schemas. Codex, ChatGPT,
and Claude are separate technical surfaces with separately documented access paths;
their adapters contain only invocation and platform metadata. Do not claim runtime
parity for a surface that has not actually been run against common fixtures.

## D-010 — No benchmark or “market” claim yet

**Status:** adopted  
**Decision:** Machine-prepared labels remain provisional. Publish neither accuracy
percentages nor “market standard” conclusions until a lawyer validates the held-out
sample and the metric calculation is inspectable.

## D-011 — ClauseMap V1 Second Amendment applied

**Status:** adopted 2026-09-20  
**Decision:** “ClauseMap V1: Second Amendment and Clarifications” controls where it
conflicts with the product brief, prior amendments, or existing Phase 1 documents.

**Conflicting prior work identified before modification:** D-003 and the product spec
changed the wedge below the new threshold; the corpus audit lacked provenance clusters
and clause-family completeness; existing evaluation fixtures lacked cluster-held-out
separation and a keyword baseline; existing span data lacked canonical offsets and an
extraction-pipeline version; older documentation combined Codex/ChatGPT; and the SEC
collector lacked verified-download caching and complete retry handling.

## D-012 — Corpus threshold and category-specific support

**Status:** amended by owner clarification on 2026-09-20  
**Decision:** ClauseMap has no privileged agreement-type or clause-family wedge.
Require at least 30 executed, non-template commercial agreements from at least 15
independent provenance clusters as an overall minimum, then disclose usable document
and cluster counts separately for every registered clause category.

**Current report:**

1. 156 local documents exist; machine screening identifies 65 potential overall-gate
   documents across 65 provisional clusters, but execution, completeness and cluster
   independence are not lawyer-validated;
2. no registered category yet has verified completeness and independent-cluster counts;
3. 152 provisional clusters include four detected duplicate relationships; and
4. principal gaps are unverified execution and party roles, redactions,
   misclassification, shared-template detection, and category-by-category completeness
   review.

**Consequence:** Do not make coverage or benchmark claims until the overall gate and
per-category support table can be inspected. Thin categories must abstain rather than
borrowing confidence from better-supported categories.

## D-013 — Orientation is component-specific

**Status:** adopted  
**Decision:** Do not assign a forced overall pro-customer/pro-supplier label. Record
orientation, textual basis, and playbook alignment for each material cap, carve-out,
loss exclusion, termination trigger, cure right, and other material component.

## D-014 — Separate deterministic evidence from model analysis

**Status:** adopted  
**Decision:** Expose deterministic evidence operations through a versioned-schema CLI.
Treat profiling, comparability, orientation, and drafting as model-mediated and
provisional. The deterministic diff compares supplied texts; it does not generate the
revision.

## D-015 — Canonical spans are mandatory evidence units

**Status:** adopted  
**Decision:** Every source span will bind a document ID, source-file hash,
extraction-pipeline version, canonical extracted text, and stable offsets. Displayed
quotations are copied from stored spans and verified by exact substring comparison.

## D-016 — Final evaluation is cluster-held-out

**Status:** adopted  
**Decision:** Separate development and final test sets by provenance cluster, exclude
the query cluster from candidates, record exclusions, include negative queries, and
compare with a plain keyword baseline. Log post-test changes in `eval/CHANGELOG.md` and
label affected results `tuned`.

## D-017 — SEC access-control gate

**Status:** satisfied 2026-09-20; continuing operational requirement  
**Decision:** `docs/DATA_ACCESS.md` records the policy check. The collector now uses a
runtime-configured identifying user agent, conservative shared rate control,
retries/backoff, clear errors, verified caching, and post-download hash verification.
The official policy must be rechecked before a material future run. Personal contact
information remains runtime configuration only.

## D-018 — The 18 clause categories are a baseline, not a scope ceiling

**Status:** adopted 2026-09-20  
**Decision:** ClauseMap's core must classify, retain, and retrieve source spans for all
18 existing clause categories. No category receives architectural, playbook,
demonstration, or evaluation priority.

The taxonomy is versioned and extensible. A proposed new category requires a stable
identifier, neutral legal-function definition, boundaries against adjacent categories,
structured attributes, provenance, and explicit provisional or validated status.
Adding a category creates a new taxonomy version and must not silently rewrite prior
labels or held-out results.

Agreement type, party roles, industry, and commercial context are ranking and
comparability signals. They do not reduce the clause taxonomy to a single agreement
type. D-012 now applies as an overall corpus minimum with transparent per-category
support and abstention.

## D-019 — No termination/liability-first implementation

**Status:** adopted 2026-09-20  
**Decision:** Remove the prior termination-and-liability-first assumption from product
scope, playbooks, demos, and evaluation. A thin vertical slice must be category-generic:
the user selects any registered category, the core retrieves source spans for that
category, and the model applies a supplied or confirmed playbook. Demonstration choices
are examples only and do not create preferred categories.

## D-020 — Deterministic quotation insertion

**Status:** adopted 2026-09-20  
**Decision:** A model identifies a stored span and relative quote offsets but does not
supply the displayed quotation. The deterministic finalizer slices canonical stored
text, rejects invalid offsets or unknown spans, and records absolute source offsets,
hashes, and pipeline version.

**Reason:** Exact-substring checking alone can still permit a model to retype source
language. Deterministic insertion makes the evidence boundary inspectable.

## D-021 — Confidential input uses local, ephemeral processing

**Status:** adopted 2026-09-20  
**Decision:** Pasted text is processed in memory; files are read from their supplied
locations and not copied into the corpus. Local run outputs are Git-ignored. The user
remains responsible for the host model and workspace's data practices.

## D-022 — Assignment demo is illustrative only

**Status:** adopted 2026-09-20  
**Decision:** The first end-to-end demo uses a fictional assignment clause and permits
public standard online terms. Assignment receives no product, taxonomy, retrieval,
playbook, or evaluation priority. The demo is machine-drafted and unvalidated.

## D-023 — Astra for Law compatibility is a target, not a verified claim

**Status:** adopted 2026-09-20  
**Decision:** Keep the workflow model-neutral and compatible with the open Agent Skill
structure used by current OpenAI surfaces. Do not claim Astra for Law runtime support
until access exists and the common fixture has actually been run.

## D-024 — ClauseMap is the definitive public product name

**Status:** adopted by owner 2026-09-20  
**Decision:** Use ClauseMap as the public project and repository name. DealBrief may be
described only as the earlier project foundation where that history is useful; it is
not a competing public product name.

## D-025 — Source-specific publication policy

**Status:** adopted by owner 2026-09-20; legal review still required before release  
**Decision:** Do not treat public accessibility as a single redistribution category.
The public repository will ordinarily publish manifests, provenance, source URLs,
hashes, collection code, and the short source passages needed for an inspectable demo.
Complete local working documents remain Git-ignored by default.

SEC EDGAR filing content may be reused in reliance on the SEC's recorded reuse policy,
and selected frozen EDGAR fixtures may be committed when they materially improve
reproducibility. Government-created material and expressly licensed sources may receive
similar source-specific treatment. Company-hosted terms and other non-SEC material will
not be bulk-republished without an identified permission, licence, or owner-approved
legal conclusion. This is a cautious release policy, not a claim that public contracts
are inherently unavailable for quotation or analysis.

## D-026 — Balanced development sample follows corpus cleanup and expansion

**Status:** adopted by owner 2026-09-20  
**Decision:** Prepare the first lawyer-review development sample after provenance
cleanup and the next corpus expansion. Deliberately vary agreement types, industries,
source kinds, and all registered clause categories. Selection for testing does not
give an agreement type or clause category product priority. Final evaluation remains
separate and cluster-held-out under D-016.

## D-027 — Demonstration playbooks remain fictional until approved

**Status:** adopted by owner 2026-09-20  
**Decision:** Keep public demonstration playbooks clearly labelled as fictional,
machine-prepared examples. Do not describe them as the owner's legal position,
universal advice, or validated market practice unless a lawyer later reviews and
expressly approves that claim.

## D-028 — Corpus expansion checkpoint

**Status:** completed 2026-09-21  
**Decision:** Stop the current collection pass at 156 successfully collected documents
from a 187-source registry. Preserve all 31 failures and their reasons. This satisfies
the approximate scale target but does not establish legal usability, independence, or
category completeness. Add further contracts after the development review identifies
specific agreement-type, category, jurisdiction, or comparability gaps—not merely to
increase the headline count.

## D-029 — Development packet covers every baseline category

**Status:** prepared; lawyer validation pending  
**Decision:** Maintain one machine-draft development case for each of the 18 baseline
categories. The current packet uses 16 distinct source documents and favors passages
with clear category-specific headings. These selections are review inputs, not legal
labels, frozen tests, or performance evidence. A lawyer must confirm or replace each
case and its matter context before it is used to tune retrieval.

## D-030 — Separate corpus clause review from negotiation evaluation

**Status:** adopted from owner review 2026-09-21  
**Decision:** Do not invent a represented client or negotiable position merely to
validate a public clause's category, completeness, structure, or source-party
orientation. Corpus review records what the source provision does using the parties'
actual contractual roles. A negotiation-retrieval evaluation is a separate layer and
must contain a real or expressly hypothetical represented party, objective, fallback,
and permitted source policy.

Standard clickwrap terms may be classified and retained as corpus evidence, but they
should not be treated as negotiated agreements or forced into an artificial
negotiation case. They are eligible as precedents only for another clickwrap input,
and every included result must identify their non-negotiated source character.

## D-031 — Comparable-document eligibility precedes clause-text similarity

**Status:** adopted from owner review 2026-09-21  
**Decision:** ClauseMap must not rank precedents primarily from semantically similar
clause language. Before clause search or ranking, profile and compare the input and
candidate agreements using supported evidence for: parties and commercial roles,
industry, agreement type/subtype, formation/document class, relative bargaining
context, governing law, transaction model, date, execution status, and provenance.

Standard clickwrap terms are eligible only when the input agreement is itself standard
clickwrap terms. A user permission toggle cannot make clickwrap language comparable to
an executed negotiated agreement. Forms, templates, amendments, and other source
classes likewise remain separately identified and must pass an explicit eligibility
rule before text similarity is considered.

Relative negotiating power is a material comparability judgment, not a deterministic
fact inferred from company size or filing status. The system may propose a formation
mode and bargaining context from source evidence, but the lawyer must confirm or
correct material assumptions. If the required metadata is unknown or comparability is
too weak, ClauseMap must lower the result or abstain.

## D-032 — Protection allocation is not the same as unfair orientation

**Status:** adopted from owner review 2026-09-21  
**Decision:** Profile a clause's legal mechanics before assigning represented-party
orientation. Record who owes the duty, who receives protection, the triggering event,
scope, exclusions, procedure, control, cap, and interaction with other provisions.
Language that protects one party does not by itself establish that the provision is
unreasonable or improperly one-sided; an indemnity necessarily allocates protection.

The required orientation label is relative to a confirmed represented party and
negotiating position. It must not be used during neutral corpus classification as a
synonym for beneficiary, burden bearer, commercial fairness, or drafting quality.
Commercial-reasonableness and playbook-deviation judgments must state the transparent
rule on which they rely.

## D-033 — External legal heuristics require source typing and owner approval

**Status:** adopted as a research process 2026-09-21; substantive proposals pending
owner review  
**Decision:** Supplement development-case review with primary authority, regulator
materials, academic research, professional-body guidance, and reputable practitioner
commentary. Record the source type, jurisdiction where relevant, and research date.
Keep evidence rules, neutral taxonomy, comparability rules, and client/playbook
preferences separate. Do not promote a researched proposition into ClauseMap's
taxonomy, prompts, playbooks, or evaluation labels until its intended use is explicit
and the owner has approved it.

**Reason:** External sources can improve coverage and reveal jurisdictional nuance,
but neither a model nor a single article or case should silently become a universal
legal rule. The first approval-pending proposals are recorded in
`docs/LEGAL_HEURISTICS_RESEARCH_ROUND_1.md`.

## D-034 — Always expose indemnity cap treatment

**Status:** adopted by owner after cross-jurisdiction research 2026-09-21  
**Decision:** Every indemnity review must state whether the obligation is subject to
the agreement's general liability cap, carved out and uncapped, subject to a separate
or higher cap, or unclear. An uncapped or unclear result must be flagged as potentially
unquantified exposure. The flag is neutral: it does not by itself mean that the clause
is unlawful, unfair, unreasonable, or contrary to the represented party's position.
Those conclusions require the contract context, governing law, and confirmed
playbook.

**Reason:** U.S., English, and Indian sources all treat the interaction between
indemnities and liability limits as a material commercial-contract drafting question.
The diagnostic rule is therefore not India-specific, although enforceability and an
acceptable cap remain jurisdiction- and matter-specific.

## D-035 — Always expose missing settlement safeguards

**Status:** adopted by owner 2026-09-21  
**Decision:** When an indemnifying party controls settlement, ClauseMap must identify
whether the agreement prevents that party from settling without consent where the
settlement would impose an admission, payment, continuing or non-monetary obligation
on the indemnified party, or would fail to provide it a complete release. Missing or
unclear safeguards must be flagged. The flag does not automatically mean that defence
or settlement control itself is unreasonable, or that the clause is unenforceable.

**Reviewed-case application:** Section 6.3 of the reviewed Customers Bank software
licence agreement gives the Indemnifying Party control of defence and settlement at
its sole cost and expense. The agreement contains no settlement-consent requirement
or the safeguards listed above, so the issue is present in that case.
