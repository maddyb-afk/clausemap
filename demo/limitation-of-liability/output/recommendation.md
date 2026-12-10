# ClauseMap recommendation

> Model-mediated analysis is provisional and requires lawyer review. Source quotations below were inserted from stored spans.

## Matter

- **Category:** limitation\_of\_liability
- **Represented party:** Customer
- **Commercial role:** customer
- **Governing law:** unknown

## Current provision

Strongly supplier-favourable. Supplier's aggregate liability is capped at only three months' fees paid, with no monetary floor, so the cap may be close to zero early in the term or after a fee dispute. The mutual exclusion of indirect loss also expressly excludes loss of data and data restoration costs, which for a customer of a technology service are often the main direct loss. Section 12.3 then applies both the cap and the exclusion to confidentiality, data protection and indemnity claims, and there is no carve-out for gross negligence, wilful misconduct or fraud. As drafted, the indemnities and data protection covenants are largely illusory for the Customer.

**Input section:** 12\. LIMITATION OF LIABILITY

```text
12. LIMITATION OF LIABILITY

12.1 Exclusion of Certain Losses. Neither party shall be liable to the other, whether in contract, tort (including negligence), breach of statutory duty or otherwise, for any indirect, incidental, special, consequential, exemplary or punitive loss or damage, or for any loss of profits, revenue, business, goodwill or anticipated savings, or for any loss, corruption or destruction of data or the cost of restoring or recovering any data, in each case arising out of or in connection with this Agreement, even if advised of the possibility of such loss.

12.2 Liability Cap. Supplier's total aggregate liability arising out of or in connection with this Agreement, whether in contract, tort (including negligence), breach of statutory duty or otherwise, shall not exceed the Fees actually paid by Customer to Supplier under this Agreement during the three (3) months immediately preceding the event giving rise to the claim.

12.3 Application. The limitations and exclusions in this Section 12 apply to all claims, including claims under Section 9 (Confidentiality), Section 10 (Data Protection) and Section 11 (Indemnities), and apply notwithstanding any failure of essential purpose of any limited remedy.
```

## Confirmed position

- **Preferred outcome:** cap of at least 12 months' fees with a fixed monetary floor; uncapped or super-capped carve-outs for confidentiality and data protection breach, IP indemnity, and gross negligence or wilful misconduct; data restoration costs recoverable as direct loss
- **Acceptable fallback:** a separate super-cap of 2-3x annual fees for data protection and confidentiality breaches, with gross negligence, wilful misconduct and IP indemnity uncapped

## Top precedents

### 1. Software License Agreement

- **Section:** 10\. LIMITATION OF LIABILITY
- **Agreement type:** technology\_license
- **Execution status:** unknown
- **Governing law:** State of Delaware
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1976923/000106594926000044/ex10_9.htm)
- **Span ID:** `span-adb83b776560df4e376e`

**Exact source quotation**

```text
except for liability arising from (i) AGEYE’s
indemnification obligations, (ii) breach of confidentiality obligations, or (iii) willful misconduct or fraud, the total aggregate
liability of AGEYE and AGEYE’s officers, directors, partners, employees, and subcontractors, to YQAI and any person or entity
claiming by or through YQAI, for any and all claims, losses, costs, or damages of any nature whatsoever, including reasonable
attorneys’ fees and costs and expert witness fees and costs (collectively, “Losses”), shall not exceed the greater
of:

10.2. | the aggregate
cash amounts actually paid by YQAI to AGEYE under this Agreement during the twelve (12) months preceding the event giving rise
to the claim; or $100,000 USD.
```

**Why comparable:** Software licence filed with the SEC in which the provider (AGEYE) licenses software to the customer (YQAI). It contains the exact cap formula the Customer is seeking: the greater of 12 months' fees actually paid and a fixed US$100,000 floor, plus carve-outs from the cap for the provider's indemnification obligations, breach of confidentiality, and wilful misconduct or fraud.

**Material differences:** The cap protects only the provider; customer liability is not capped in this span, which is more customer-favourable than a mutual cap. However, section 10.3 of the same span brings the provider's IP-infringement liability for third-party claims back under the general cap, so the indemnification carve-out in 10.1 does not in practice uncap the IP indemnity. There is no gross negligence carve-out (only wilful misconduct or fraud) and no data protection carve-out. The governing law is Delaware.

**Confidence and caveats:** high — The section label shown in the report ('9.2.1.5') is a heading-extraction artifact; the quoted text is section 10 (Limitation of Liability) of the filing.; The '10.2. \|' marker inside the quotation is a table-extraction artifact. In the filing, the greater-of formula is the continuation of section 10.1.; Execution status is unknown and has not been verified against the filed signature page.; Read section 10.3 alongside 10.1: on the face of the text, the carve-out for indemnification obligations and the cap on IP-infringement claims are in tension, and a court would have to reconcile them.

**Issue-level orientation**

- cap amount and floor: `favours_represented_party` — Greater of fees actually paid in the 12 months preceding the event giving rise to the claim, or US$100,000. Alignment: Matches the preferred position: 12-month lookback with a fixed monetary floor.
- carve-outs from the cap: `mixed` — Indemnification obligations, breach of confidentiality, and wilful misconduct or fraud are excluded from the cap, but 10.3 re-caps third-party IP-infringement liability. Alignment: Partly aligns. It supports the confidentiality and wilful-misconduct carve-outs. It does not support an uncapped IP indemnity, gross negligence, or data protection.
- mutuality: `favours_represented_party` — The cap is expressed to limit only AGEYE's liability. Alignment: More favourable than the Customer requested, but a supplier will rarely accept a one-way cap. Treat it as evidence of the floor mechanism, not of one-way caps.

### 2. AMENDED AND RESTATED SOFTWARE LICENSE AGREEMENT BETWEEN THE COMPANY AND SWIRLDS,

- **Section:** 9\. LIMITATION OF LIABILITY.
- **Agreement type:** technology\_license
- **Execution status:** unknown
- **Governing law:** State of Texas
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/842013/000121390020016177/ea123621ex10-1_coroglobal.htm)
- **Span ID:** `span-c02536e7610075e07f72`

**Exact source quotation**

```text
The limitations on liability and the exclusion of damages provided in Sections 9.1 and 9.2 shall not apply to: (a) any breach
by Customer of Section 2 (License) of this Agreement; (b) Licensor’s indemnity obligations under Section 7 (Indemnification);
(c) a breach by either party of Section 8 (Confidentiality); or (d) any liability arising out of the fraud, gross negligence or
willful misconduct of a party.
```

**Why comparable:** Software licence between a licensor and a customer (Swirlds), filed with the SEC. Its section 9.3 is the clearest retrieved example of carve-outs that disapply both the cap (9.1) and the indirect-loss exclusion (9.2), covering the licensor's indemnity obligations, either party's confidentiality breach, and fraud, gross negligence or wilful misconduct.

**Material differences:** Section 9.1 caps liability at the amounts paid for the software and services that are the subject of the claim, with no lookback period and no floor, which is weak for a customer. Section 9.2 excludes 'loss of use, data' as consequential damages, against the Customer's data-restoration objective. The carve-outs also benefit the licensor, through the exclusion for the customer's breach of the licence grant. The governing law is Texas.

**Confidence and caveats:** medium — Execution status is unknown.; The scope of the licensor's indemnity under Section 7 was not reviewed; confirm that it covers third-party IP infringement before citing this precedent for an uncapped IP indemnity.; It is a software licence, not a services MSA, so its pricing and risk allocation may differ.

**Issue-level orientation**

- scope of carve-outs (cap and exclusion): `mutual` — Sections 9.1 and 9.2 'shall not apply to' the licensor's indemnity, either party's confidentiality breach, or fraud, gross negligence or wilful misconduct. Alignment: Strongly aligns on structure: it supports carving confidentiality breach, the supplier's indemnity and gross negligence/wilful misconduct out of both the cap and the exclusion, not merely the cap. Whether the indemnity extends to IP depends on Section 7, which is not reviewed here.
- cap amount: `favours_counterparty` — Limited to amounts paid for the software and services that are the subject of the claim. Alignment: Does not support the 12-month cap or the floor.
- data loss: `favours_counterparty` — Section 9.2 lists loss of data within excluded consequential damages, subject to the 9.3 carve-outs. Alignment: Against the Customer's position that data restoration costs are direct loss.

### 3. SOFTWARE LICENSE AGREEMENT DATED AS OF DECEMBER 6, 2024, BETWEEN LEDDARTECH HOLD

- **Section:** 10\. \| LIMITATION OF LIABILITY.
- **Agreement type:** technology\_license
- **Execution status:** appears\_executed\_unverified
- **Governing law:** State of New York
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1981462/000121390024108027/ea020805305ex10-36_leddar.htm)
- **Span ID:** `span-a00879258a24e9f72fc0`

**Exact source quotation**

```text
EXCEPT FOR (A) EACH PARTY’S GROSS NEGLIGENCE OR WILLFUL MISCONDUCT OR (B) EACH
PARTY’S BREACH OF CONFIDENTIALITY OBLIGATIONS HEREUNDER (COLLECTIVELY, THE “ EXCLUDED LIABILITIES ”), EACH PARTY’S AGGREGATE
LIABILITY ARISING OUT OF OR IN CONNECTION WITH THIS AGREEMENT (REGARDLESS OF THE NATURE OF THE CLAIM) SHALL NOT EXCEED THE GREATER OF
(A) THE PRE-PAID ROYALTY OR (B) ROYALTIES PAID FOR THE PARTICULAR LICENSOR PRODUCTS AND RELATED MAINTENANCE GIVING RISE TO THE CLAIM.
```

**Why comparable:** Software licence filed with the SEC (LeddarTech, December 2024, New York law). It defines 'Excluded Liabilities' (gross negligence or wilful misconduct, and breach of confidentiality) once and uses that definition to disapply both the cap in 10.1 and the consequential-loss exclusion in 10.2. That is a clean drafting technique worth borrowing.

**Material differences:** The cap is royalty-based (the greater of the pre-paid royalty or royalties paid for the products giving rise to the claim), not a fees lookback, and it has no fixed monetary floor. There is no carve-out for indemnities or data protection. Because it is a royalty-bearing licence, not a services agreement, the cap metric does not transfer directly.

**Confidence and caveats:** medium — The metadata says the agreement appears executed, but this has not been verified.; Party roles are not restated in this span; confirm from the full agreement which party pays the royalties before relying on the cap metric by analogy.

**Issue-level orientation**

- gross negligence, wilful misconduct and confidentiality carve-outs: `mutual` — Defined as 'Excluded Liabilities' and carved out of both the cap and the consequential-loss exclusion. Alignment: Aligns with the preferred carve-outs, and supplies a defined-term structure for the revision.
- cap metric: `unclear` — Greater of the pre-paid royalty or royalties paid for the particular products and related maintenance giving rise to the claim. Alignment: Not directly comparable to a services fee cap. It shows only that greater-of formulations are used.

## Drafting alternatives

### Preferred Position

Supplier's total aggregate liability shall not exceed the greater of (a) the Fees paid and payable in the twelve (12) months preceding the event giving rise to the claim and (b) \[US$1,000,000\]. Sections 12.1 and 12.2 shall not apply to the Excluded Liabilities, being (i) a party's gross negligence, wilful misconduct or fraud, (ii) a party's breach of Section 9 (Confidentiality) or Section 10 (Data Protection), and (iii) Supplier's indemnification obligations under Section 11, including for third-party intellectual property infringement claims. Reasonable costs of restoring or recovering Customer Data lost or corrupted as a result of Supplier's breach constitute direct loss.

### Moderate Fallback

Supplier's total aggregate liability shall not exceed the greater of (a) the Fees paid and payable in the twelve (12) months preceding the event giving rise to the claim and (b) \[US$500,000\], save that Supplier's aggregate liability for breach of Section 9 (Confidentiality) or Section 10 (Data Protection) shall not exceed \[three (3)\] times the Fees paid and payable in that period. Gross negligence, wilful misconduct, fraud and Supplier's intellectual property indemnity remain outside both Sections 12.1 and 12.2.

### Minimal Amendment

Replace 'three (3) months' with 'twelve (12) months' in Section 12.2; delete Section 12.3; and add: 'Nothing in this Section 12 limits or excludes a party's liability for fraud, gross negligence or wilful misconduct.'

## Proposed revision

```text
12. LIMITATION OF LIABILITY

12.1 Exclusion of Certain Losses. Subject to Section 12.3, neither party shall be liable to the other for any indirect, incidental, special, consequential, exemplary or punitive loss or damage, or for any loss of profits, revenue, business, goodwill or anticipated savings, arising out of or in connection with this Agreement, even if advised of the possibility of such loss. The reasonable costs of restoring, recovering or reconstituting Customer Data lost, corrupted or destroyed as a result of Supplier's breach of this Agreement are direct losses and are not excluded by this Section 12.1.

12.2 Liability Cap. Subject to Section 12.3, each party's total aggregate liability arising out of or in connection with this Agreement shall not exceed the greater of (a) the Fees paid and payable under this Agreement in the twelve (12) months immediately preceding the event giving rise to the claim and (b) [US$1,000,000].

12.3 Excluded Liabilities. Sections 12.1 and 12.2 shall not apply to: (a) a party's fraud, gross negligence or wilful misconduct; (b) a party's breach of Section 9 (Confidentiality) or Section 10 (Data Protection); or (c) Supplier's obligations under Section 11 (Indemnities), including in respect of third-party claims of intellectual property infringement.
```

## Drafting rationale

The revision takes the 12-month lookback and greater-of floor from AGEYE/YQAI and the single carve-out clause disapplying both the cap and the exclusion from Swirlds 9.3 and LeddarTech's 'Excluded Liabilities'. It reverses the sample's 12.3, which pulled confidentiality, data protection and indemnity claims inside the cap. It moves data restoration costs from excluded loss to recoverable direct loss, and it makes the cap mutual, which is the expected trade for asking a supplier to lift its own cap. The drafting alternatives state the Customer's opening ask (a cap on Supplier only); the proposed revision deliberately offers mutuality, so check with the client that it accepts a cap on its own liability.

## Negotiation notes

Lead with the floor and the 12-month lookback. A three-month cap with no floor can fall to near zero, so the indemnities and data protection covenants are worth little, and the AGEYE precedent shows a 12-month cap with a fixed floor in an SEC-filed software agreement. Expect the Supplier to resist uncapped data protection liability: none of the three precedents carves out data protection, so hold the super-cap fallback (two to three times annual fees) in reserve rather than the uncapped position. Insist that gross negligence, wilful misconduct and fraud sit outside both the cap and the exclusion; all three precedents support at least wilful misconduct and confidentiality carve-outs. On the IP indemnity, anticipate the AGEYE 10.3 pattern (indemnity carved out, then re-capped) and close it with express wording.

A mechanical comparison is provided in `redline.diff`.

## Human-review flags

- None of the three retrieved precedents carves data protection breach out of the cap, and none treats data restoration costs as direct loss. Those elements of the preferred position currently have no corpus support and rest on the lawyer's own judgment and market knowledge.
- AGEYE/YQAI section 10.3 re-caps IP-infringement liability despite the indemnification carve-out in 10.1. Confirm how the full agreement reconciles the two before citing it in support of an uncapped IP indemnity.
- Governing law of the matter is unknown. The precedents are governed by Delaware, Texas and New York law. Whether gross negligence can be excluded or limited, and how 'direct' and 'consequential' loss are characterised, differs materially between jurisdictions. English courts, for example, have traditionally read 'consequential loss' as losses within the second limb of Hadley v Baxendale, a much narrower category than US drafting usage assumes.
- Execution status of all three precedents is unverified, and none is a services MSA. Two are software licences and one is a royalty-bearing licence.
- Because the proposed revision is mutual, the uncapped confidentiality and data protection carve-outs also expose the Customer to unlimited liability for its own breaches. Confirm the client accepts this or limit carve-out (b) to Supplier.
- Under a mutual cap, the Supplier will ask that the Customer's obligation to pay Fees properly due sits outside the cap. That is customary and should be conceded if raised.
- The bracketed floor amounts are placeholders and must be set by reference to deal value and the Customer's actual data-loss exposure.
- Orientation and drafting analysis are machine-generated and have not been lawyer-validated.

## Limitations

This demonstration uses a fictional input and three SEC-filed agreements retrieved from the local corpus. It is source-grounded negotiation support, not legal advice, an enforceability opinion, evidence of negotiated market practice, or a substitute for reviewing the full source agreements and the governing law.
