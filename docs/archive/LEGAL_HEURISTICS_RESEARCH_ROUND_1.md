# Legal heuristics research — round 1

**Research date:** 2026-09-21  
**Scope:** renewal/clickwrap, fees and payment, and indemnification  
**Status:** proposals for lawyer review; not approved ClauseMap rules

## Purpose

This memo supplements the owner's review of the first three development cases with
external legal and contracting sources. It does not treat an article, case, empirical
paper, or model output as a universal rule. Each proposed heuristic must be approved,
modified, or rejected by the owner before it is added to a taxonomy, playbook, prompt,
or evaluation label.

The fourth development case, licence grant, is intentionally deferred until this
round is resolved.

## How ClauseMap should use legal research

ClauseMap should keep four kinds of proposition separate:

1. **Evidence rule:** what the document actually says and whether the source passage
   is complete and verifiable.
2. **Taxonomy rule:** the neutral fields needed to describe what a clause does.
3. **Comparability rule:** whether a source agreement is suitable precedent for the
   input agreement and issue.
4. **Playbook or legal rule:** whether a position is acceptable for a represented
   party, or what a particular jurisdiction requires.

A proposition may belong to more than one layer, but the product must identify which
layer is being used. Jurisdiction-specific rules must carry the jurisdiction, source,
and research date. Practice guidance may inform a proposed heuristic, but it must not
be described as binding law or as evidence of a universal “market standard.”

## Source hierarchy used in this round

1. Primary authority and official regulators.
2. Peer-reviewed or established academic research.
3. Professional bodies and bar-association materials.
4. Reputable practitioner commentary, used as practical guidance rather than law.

Black's Law Dictionary is a proprietary legal dictionary and is useful for checking
terminology, not by itself for deciding transactional drafting or enforceability. The
current official edition is commercially published by Thomson Reuters. No proprietary
definitions were copied into this memo. If the owner supplies an authorised excerpt,
it can be considered with the other sources.

## A. Renewal and clickwrap

### Existing owner judgments retained

- Renewal classification does not require inventing a hypothetical client.
- A clickwrap clause may be classified neutrally even though its customer generally
  accepts or declines the terms rather than negotiating them.
- Standard clickwrap terms are eligible as precedents only for a clickwrap input and
  must be identified as non-negotiated standard terms.
- If a customer-side negotiated position is actually in issue, affirmative renewal
  may be preferred to automatic renewal; that preference belongs in a confirmed
  playbook, not in the neutral taxonomy.

### Proposed heuristics for approval

**R1 — Separate formation from renewal substance.**  Record whether assent was by
clickwrap, browsewrap, sign-in-wrap, signed agreement, or another evidenced method.
Then separately profile the renewal mechanism. Do not infer enforceability merely
because the commercial renewal language is clear.

**R2 — Profile the full renewal mechanism.**  Extract renewal type, each renewal
period, opt-out deadline, permitted notice method, recipient/address or interface,
price-change mechanism, reminder obligation, cancellation route, and consequences of
missing the window. Cross-reference fees, termination, and modification provisions.

**R3 — Preserve assent evidence.**  For online terms, record the terms version, the
text and placement of the notice if available, the affirmative action said to express
assent, and any evidence gap. A contract text alone may establish the stated mechanism
but usually cannot prove what a particular user saw or did.

**R4 — Treat conspicuous notice and unambiguous assent as legal-review issues.**  U.S.
appellate decisions distinguish interfaces that reasonably communicate terms and
obtain assent from passive or inconspicuous designs. ClauseMap may flag these factors,
but should not issue a universal enforceability conclusion because the result depends
on interface facts, jurisdiction, and the particular terms.

**R5 — Apply jurisdiction and customer-type checks.**  Consumer negative-option and
automatic-renewal rules may impose disclosures, consent, reminder, cancellation, or
recordkeeping duties. Business-to-business and consumer agreements must not be
treated as interchangeable. The FTC's 2024 amended negative-option rule was vacated
in 2025, and the FTC began a new rulemaking process in 2026; therefore ClauseMap must
not present the vacated rule as current binding federal law.

**R6 — Use behavioural research as context, not doctrine.**  Research indicating
consumer inattention or inertia may justify reviewing disclosure and cancellation
friction. It does not prove invalid assent or supply a legal conclusion for a specific
agreement.

### Principal sources

- *Berman v. Freedom Financial Network, LLC*, 30 F.4th 849 (9th Cir. 2022): online
  assent analysis focused on reasonably conspicuous notice and an action that
  unambiguously manifests assent.
  <https://law.justia.com/cases/federal/appellate-courts/ca9/20-16900/20-16900-2022-04-05.html>
- *Meyer v. Uber Technologies, Inc.*, 868 F.3d 66 (2d Cir. 2017): distinguishes forms
  of online contracting and analyses notice and assent in the interface context.
  <https://law.justia.com/cases/federal/appellate-courts/ca2/16-2750/16-2750-2017-08-17.html>
- Juliet M. Moringiello, “Signals, Assent and Internet Contracting,” 57 Rutgers Law
  Review 1307 (2005): explains the continuing role of substantive assent doctrine in
  electronic contracting. <https://papers.ssrn.com/sol3/papers.cfm?abstract_id=859485>
- Stephanie J. Haun and Katherine E. Robinson, “Do You Agree?: The Psychology and
  Legalities of Assent to Clickwrap Agreements,” 28 Richmond Journal of Law &
  Technology 623 (2024): reviews legal and behavioural issues in online assent.
  <https://scholarship.richmond.edu/jolt/vol28/iss4/1/>
- FTC, Negative Option Rule ANPR (2026): records that the 2024 amended rule was
  vacated and describes the renewed rulemaking process.
  <https://www.ftc.gov/system/files/ftc_gov/pdf/p064202negativeoptionruleanprm.pdf>
- Liran Einav, Benjamin Klopack, and Neale Mahoney, “Selling Subscriptions” (NBER
  Working Paper 31547): empirical work on consumer attention and subscriptions.
  <https://www.nber.org/papers/w31547>

## B. Fees and payment

### Existing owner judgments retained

- The reviewed section and pricing exhibit belong in the fees/payment category.
- The available language is not complete enough to establish whether the stated
  licence fee applies monthly, annually, over the full term, or on another basis.
- Maintenance and other fees must be considered rather than reducing the arrangement
  to a single headline amount.
- The sentence making the Licensee both invoice and pay the Licensor is an apparent
  drafting error or ambiguity; ClauseMap must flag it and must not silently repair it.
- No-offset, late-interest, collection-cost, suspension, tax, audit, and audit-cost
  provisions protect the Licensor. Dispute and pre-suspension notice protections
  protect the Licensee to a limited extent.

### Proposed heuristics for approval

**F1 — Never infer a missing unit or period.**  A monetary amount is not a complete
fee formula unless the source establishes the relevant unit, frequency, volume,
milestone, term, or other basis. Use `unclear` and identify the missing element.

**F2 — Assemble the payment architecture across linked provisions.**  Review the
operative clause, order form, fee schedule, renewal/term provisions, service levels,
taxes, and termination consequences. If a necessary schedule, definition, or
cross-reference is absent or redacted, mark the relevant payment question incomplete
and abstain from a definitive answer.

**F3 — Profile payment components separately.**  At minimum record payer, payee,
amount or formula, currency, invoice trigger, payment deadline, recurrence, taxes,
expenses, disputed-amount procedure, set-off, interest, collection costs, suspension,
audit rights and cost shifting, refunds/credits, price changes, and post-termination
amounts.

**F4 — Preserve internal contradictions.**  If party roles, amounts, formulae, or
timing conflict, quote the conflicting stored spans and label the point ambiguous.
The model may explain the likely drafting issue but must never substitute corrected
language and present it as the source agreement.

**F5 — Do issue-level orientation.**  No-set-off, interest, suspension, and audit
rights are distinct components. State whom each protects or burdens before making a
represented-party orientation assessment. Notice and genuine-dispute carve-outs may
partly counterbalance a supplier remedy without making the overall clause simply
“mutual.”

**F6 — Treat enforceability and fairness as jurisdiction-specific.**  Interest rates,
set-off restrictions, payment timing, tax allocation, unfair-terms controls, and
suspension remedies can be affected by governing law and customer type. The neutral
extractor records the language; a legally sourced jurisdiction module or lawyer
supplies any conclusion about enforceability.

### Principal sources

- World Commerce & Contracting, *Contracting Principles — Payment Terms*: recommends
  express treatment of due dates, invoicing, disputes, payment methods/currencies,
  late-payment protection, and set-off, while recognising both supplier and customer
  interests. This is professional guidance, not binding law.
  <https://www.worldcc.com/Portals/IACCM/WorldCC%20Contracting%20Principles.pdf>
- Crowell & Moring, “How to Reduce the Risk of Commercial Disputes Through Better
  Contracts”: practical guidance on precise set-off language, late-payment remedies,
  suspension, interest, and termination consequences. This is practitioner guidance,
  not universal law.
  <https://www.crowell.com/en/insights/publications/how-to-reduce-the-risk-of-commercial-disputes-through-better-contracts>
- World Commerce & Contracting, *Contract Clause Linkages Guide*: supports reviewing
  payment together with linked liability, indemnity, and termination provisions.
  <https://www.worldcc.com/resource/contract-clause-linkages-guide-doc.html>

## C. Indemnification

### Existing owner judgments retained

- First describe who owes the duty, who receives the protection, and why it is
  triggered. Do not equate protection with unfair favouritism.
- A Licensor's IP-infringement indemnity protects the Licensee against the specified
  third-party claims.
- Excluding claims caused by unauthorised Licensee modifications is a reasonable
  boundary protecting the Licensor.
- A reciprocal Licensee indemnity for claims caused by its unauthorised changes can be
  a reasonable protection for the Licensor.
- Defence and settlement control naturally relates to the indemnifying party bearing
  the cost; control alone is not evidence of unfairness.
- A consequential-loss or other liability limitation nested in the indemnity section
  should receive both supported taxonomy labels.

### Proposed heuristics for approval

**I1 — Profile mechanics before evaluation.**  Record indemnitor, protected parties,
covered claims and losses, causation standard, exclusions, first- or third-party
scope, defence duty, trigger/tender, notice, counsel/control, settlement, cooperation,
mitigation, survival, insurance, monetary cap, basket/deductible, liability-cap
interaction, and exclusive-remedy language.

**I2 — Do not collapse “defend,” “indemnify,” and “hold harmless.”**  Record each verb
and the associated trigger separately. Depending on wording and governing law, a duty
to defend may arise before final fault or indemnity is established.

**I3 — Determine first-party and third-party scope explicitly.**  Do not infer that an
indemnity covers direct claims between the contracting parties, enforcement costs, or
attorneys' fees unless the language and applicable law support that conclusion.

**I4 — Profile settlement safeguards (owner approved 2026-09-21).**
Record who controls settlement and whether consent is required, may not be
unreasonably withheld, or is unnecessary. Also record whether a settlement may impose
an admission, payment, continuing duty, non-monetary relief, or inadequate release on
the protected party. Missing protection must be flagged. Whether it is acceptable or
a playbook deviation remains a matter-specific judgment.

**I5 — Always record cap interaction (owner approved 2026-09-21).**  State whether indemnity is inside the general
liability cap, outside it, subject to a super-cap, separately capped, or unclear. If
the agreement contains no applicable cap, flag potentially unquantified exposure.
Whether that result is unacceptable is a playbook judgment, not a universal taxonomy
conclusion.

**I6 — Use two different outputs: allocation and orientation.**  “Protects the
Licensee” or “burdens the Licensor” describes the source mechanics. “Favours the
represented party,” “aligned,” or “unacceptable” requires a confirmed represented
party and negotiating position. A commercially reasonable protection can still
allocate risk to one party.

**I7 — Permit supported multi-label classification.**  Indemnity language may also
perform limitation-of-liability, insurance, defence-control, or remedies functions.
Apply each supported label and explain the interaction rather than forcing the entire
section into one category.

**I8 — Flag governing-law dependence.**  Duties to defend, first-party scope,
fee-shifting, the meaning of “hold harmless,” and anti-indemnity rules vary by
jurisdiction and sometimes by industry. ClauseMap should retrieve the text and raise
the issue, but should not generalise a rule from one state's decision.

### Principal sources

- American Bar Association, “Negotiating Indemnity”: distinguishes indemnification,
  defence, and hold-harmless concepts; discusses defence funding/control, settlement,
  and the relationship with liability limits. This is professional commentary.
  <https://www.americanbar.org/groups/litigation/resources/newsletters/corporate-counsel/negotiating-indemnity/>
- American Bar Association, “Recent Decisions Provide Guidance on Drafting and
  Enforcing Indemnity Provisions”: emphasises the contract as a whole, governing-law
  variation, third-party/direct-claim distinctions, and precise drafting.
  <https://www.americanbar.org/groups/franchising/resources/franchise-lawyer/2023-fall/recent-decisions-provide-guidance-drafting-enforcing-indemnity-provisions/>
- *Crawford v. Weather Shield Manufacturing, Inc.*, 44 Cal.4th 541 (2008):
  California-specific authority illustrating that an express contractual duty to
  defend can be distinct from ultimate indemnity liability.
  <https://law.justia.com/cases/california/supreme-court/2008/s141541/>
- World Commerce & Contracting, *Contract Clause Linkages Guide*: supports reviewing
  indemnity together with liability caps, insurance, warranties, and remedies.
  <https://www.worldcc.com/resource/contract-clause-linkages-guide-doc.html>

## Proposed approval method

The owner may respond to each numbered item with `approve`, `modify`, or `reject`, plus
any qualification. Approval will cause the item to be routed to the appropriate
version-controlled location:

- evidence and abstention rules → skill references and schemas;
- neutral fields → taxonomy;
- source eligibility and ranking → comparability/retrieval policy;
- represented-party preferences → demonstration playbook only;
- jurisdiction-specific propositions → a cited legal-rule note, never a universal
  heuristic.

After approval, tests should verify schema presence and output behaviour. The tests
cannot establish that a legal judgment is correct; legal validation remains recorded
separately.
