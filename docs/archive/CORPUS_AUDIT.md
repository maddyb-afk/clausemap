# ClauseMap corpus audit

Audit snapshot: 2026-09-20  
Machine-readable inventory: `corpus/manifest.csv`  
Machine-readable summary: `corpus/audit_summary.json`  
Human validation status: none of the legal classifications has been lawyer-validated

## Executive finding

ClauseMap has reached its approximate collection target: 156 local documents from a
187-source registry. The local corpus contains 125 SEC filing exhibits and 31 standard
online terms. Thirty-one failures remain recorded and no registry source is silently
unattempted.

The number 156 is a collection result, not a claim that every file is an executed,
complete, independent or useful precedent. Automated screening identifies 65
potentially eligible executed, non-template, non-duplicate agreements across 65
provisional clusters. A lawyer must still confirm execution, provenance independence,
and category-specific completeness before the corpus threshold is treated as met.

## Inventory

| Measure | Count |
| --- | ---: |
| Registry sources | 187 |
| Local cleaned documents | 156 |
| Standard online terms | 31 |
| SEC filing exhibits | 125 |
| Recorded failures | 31 |
| Not attempted | 0 |
| Provisional provenance clusters | 152 |
| Detected duplicate relationships | 4 |
| Documents with redaction/omission indicators | 46 |
| Machine-screened potential overall-gate documents | 65 |
| Machine-screened potential overall-gate clusters | 65 |
| Canonical evidence spans | 7,609 |

Every registry row has a stable source-derived document ID. Successful rows record
source and extracted hashes, retrieval date, source URL, local filename, extraction
state and provisional review metadata. Missing information remains `unknown`.

## What the original five labels mean

The original discovery labels are not the ClauseMap clause taxonomy and are not
industries. They record how sources were found:

1. technology and online-service sources;
2. IP and technology-licence exhibits;
3. sales, distribution, reseller and commercialization exhibits;
4. supply, procurement and manufacturing exhibits; and
5. corporate-transaction and alliance exhibits.

The current successful counts under those labels are 31, 41, 27, 25 and 32
respectively. They remain discovery history because opening-page inspection repeatedly
showed that a filing description can misstate the actual instrument.

## Provisional agreement types and document nature

Opening-text rules currently identify the local corpus as:

| Provisional agreement type | Documents |
| --- | ---: |
| Technology licence | 41 |
| Corporate transaction | 33 |
| Standard online service terms | 31 |
| Supply/manufacturing | 20 |
| Sales/distribution | 10 |
| Commercialization | 7 |
| Services | 6 |
| Preliminary agreement or LOI | 3 |
| Termination agreement | 2 |
| Negotiation agreement | 1 |
| Novation | 1 |
| Warrant | 1 |

Separately, the document-nature screen finds 66 executed-agreement candidates, 43
unclassified SEC exhibits, 31 standard online terms, eight amendments/supplements and
eight forms/templates. The execution screen is intentionally conservative: 72 SEC
documents appear executed, 45 remain unknown and eight appear to be forms/templates.
These counts can overlap differently because “document nature” and “execution status”
answer different questions.

## Metadata extraction

The audit extracts only metadata supported by recognizable source text and marks it as
machine-generated. Among the 156 local documents it currently identifies:

- 71 effective-date candidates;
- 45 governing-law candidates; and
- 37 two-party recital candidates.

These values improve filtering and create a focused review queue. They are not client
instructions or validated legal conclusions. Party-role and industry metadata remains
`unknown` unless separately reviewed.

## Duplicates and provenance clusters

Normalized hashes and eight-word shingle comparisons detect four relationships:

- ChampionX/Apergy versions of the same intellectual-property matters agreement;
- GRAIL/Illumina versions of the same commercialization amendment;
- two substantially identical Verde Bio merger filings; and
- the Medley merger agreement filed by related entities.

Duplicate files are retained. The manifest links each later document to the provisional
cluster root. All other local documents receive stable singleton cluster IDs, clearly
marked `machine_singleton_unvalidated`. Sister agreements or materially shared
templates may remain undetected, so 152 is a provisional upper bound rather than a
lawyer-confirmed independent-cluster count.

## Manual extraction inspection

The audit manually inspected opening text and representative substantive sections from
older and newly collected documents. The review confirmed several systemic issues:

- filing descriptions sometimes point to termination agreements, letters of intent,
  warrants, novations or amendments rather than the advertised agreement type;
- SEC HTML often preserves text but not semantic heading tags, so 125 extracts require
  heading/structure review even though the canonical segmenter can identify many
  numbered and all-caps section boundaries;
- 46 exhibits contain omission or confidential-treatment markers;
- short exhibits are often genuine amendments, side letters or simple agreements, not
  necessarily failed downloads; and
- large merger agreements extracted substantively, but tables of contents can create
  noisy preliminary spans.

Representative newly collected supply, licence and corporate-transaction agreements
were checked against their local opening pages. The inspected text included party
recitals, agreement titles, section tables and substantive provisions rather than SEC
navigation or filing-index pages.

## Failures

The 31 recorded failures comprise 20 SEC exhibits and 11 company-hosted legal pages.
Failure classes are:

- 23 implausibly short or empty substantive extractions;
- seven HTTP errors, including four missing pages and three access denials; and
- one timeout.

Raw SEC responses from the expansion run are cached with SHA-256 sidecars and verified
before reuse. Existing successful documents were not downloaded again. Failures remain
visible in `docs/archive/COLLECTION_REPORT.md`; ClauseMap does not bypass access controls or
lower its minimum-content check to inflate the corpus.

## Clause-category coverage

All 18 baseline clause categories produce deterministic search candidates in the local
index. Machine candidate-document counts range from 33 for renewal to 143 for
termination. Those figures demonstrate that the search cues return material; they do
not prove legally correct classification, clause completeness or usefulness.

A document may be complete for one category and unusable for another. Lawyer review
must therefore record, for each evaluated category:

1. whether the provision is actually present;
2. the correct section and boundaries;
3. whether definitions, schedules, amendments or redactions affect interpretation;
4. whether the source belongs to an independent provenance cluster; and
5. whether the retrieved passage is genuinely useful for the stated matter.

No category, including termination or limitation of liability, receives priority or
may borrow confidence from another category.

## Overall corpus gate

The configured floor is 30 executed, non-template commercial agreements from at least
15 independent provenance clusters. Machine screening now yields 65 possible documents
across 65 provisional clusters, so there is a sufficiently large queue for lawyer
validation. The gate remains **not human validated** because:

- apparent execution can be misclassified;
- singleton clusters may share an undetected template or transaction lineage;
- redactions may affect different clause categories differently; and
- material definitions or incorporated documents may be missing.

The project must not convert the provisional 65/65 count into a validated threshold or
resume claim without the prescribed review.

## Rights and publication

The SEC states that EDGAR public filing content is free to access and reuse. ClauseMap
records that policy while applying a source-specific release posture. Company-hosted
terms are not treated as public domain merely because they are accessible online.

Complete working documents remain Git-ignored by default. The public repository will
ordinarily contain source URLs, filing identifiers, dates, hashes, derived metadata,
collection tooling and the short quotations required for an inspectable demonstration.
Selected SEC fixtures may be frozen when they materially improve reproducibility.
Counsel should review the final repository contents before public release.

## Required lawyer-review queue

Before a document is relied on as validated precedent, confirm:

1. actual agreement type and subtype;
2. parties and commercial roles;
3. executed, form, standard-terms or amendment status;
4. effective date and governing law;
5. provenance-cluster independence;
6. completeness for the clause category being evaluated;
7. clause boundaries and exact source citation;
8. the effect of redactions, schedules and incorporated documents; and
9. whether the proposed public quotation and source treatment are acceptable.

Until then, manifest rows remain `not_human_validated` and category tags remain
`machine_candidate_unvalidated`.
