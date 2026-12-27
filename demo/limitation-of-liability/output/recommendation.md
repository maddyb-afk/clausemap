# ClauseMap recommendation

> Model-mediated analysis is provisional and requires lawyer review. Source quotations below were inserted from stored spans.

## Matter

- **Category:** limitation\_of\_liability
- **Represented party:** Customer
- **Commercial role:** customer
- **Governing law:** New York

## Current provision

Section 12 is strongly Supplier-favourable. 12.1 is framed as mutual, but it also excludes loss or corruption of data and "the cost of restoring or recovering any data", which is a loss that in practice falls on Customer and is the opposite of its instruction. 12.2 caps Supplier's liability alone, at the Fees actually paid in the three months before the event, with no monetary floor; early in the term that could be close to nothing. As drafted, Customer's own liability is not capped. 12.3 then closes the usual exits by applying the cap and the exclusions to confidentiality, data protection and indemnity claims, and says nothing about gross negligence or wilful misconduct.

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

### 1. SEALSQ Corp — Master Purchase Agreement

- **Section:** 22\. LIMITATION OF LIABILITY .
- **Agreement type:** equipment\_purchase\_lease
- **Execution status:** appears\_executed\_unverified
- **Governing law:** New York
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1951222/000119380523000183/e618181_ex10-27.htm)
- **Span ID:** `span-3190aa31b89f71b105d1`

**Exact source quotation**

```text
Except for Supplier’s obligations in Section 19 (Indemnification) other than for
Replacement Product Costs (Supplier’s obligations for Replacement Product Costs under Section 19 being subject to the limitations
set forth in the remaining below provisions of this Section 22.2 and Supplier’s indemnification obligations under clause
(ii) of Section 19.1, which obligations are subject to the limitations contained in Section 22.4); for breach of a party’s
obligations of confidentiality under Section 20; and violation or infringement by one party of the Intellectual Property of the
other party or a third party, the total aggregate liability of a Party to the other Party, and such other Party’s affiliates,
and their respective directors, officers, partners, employees and subcontractors for any damages of any kind, in respect of all
claims or demands under this Agreement and the CSI Agreement shall not exceed an amount (the “Aggregate Liability Limit”)
equal to the greater of (i) five million dollars (US$5,000,000) or (ii) the amount of monies cumulatively paid by Cisco and the
Authorized Purchasers to Supplier for Products for the twelve (12) month period immediately preceding the first notice of the event
giving rise to such liability that is either: (a) received by Cisco from Supplier; or (b) sent by Cisco to Supplier.
```

**Why comparable:** This is the closest match for the two points on the cap itself. It sets the limit at the greater of a stated sum (US$5,000,000) and the money paid in the preceding twelve months, so the floor is an actual figure and not a redaction. The same sentence takes the supplier's indemnities (with exceptions), breach of confidentiality and infringement of a third party's intellectual property outside the limit. The text refers throughout to Cisco as the buyer, which is the position Customer is in here.

**Material differences:** It is a master purchase agreement for goods ("Products"), not a services agreement, and the machine-assigned type is equipment purchase. The cap is mutual ("a Party to the other Party"), and it is a single limit across this agreement and a second one (the "CSI Agreement"). The indemnity carve-out is qualified: Replacement Product Costs and the obligations in clause (ii) of Section 19.1 stay under a limit. Data protection, gross negligence and wilful misconduct are not named in the passage, and Section 22.3 of the same agreement excludes "loss of data" as a consequential loss. Governing law is recorded as New York, as here.

**Confidence and caveats:** medium — Goods, not services: use it for the shape of the cap, not as a comparable services deal.; Section 19 and Section 22.4, which qualify the indemnity carve-out, are not fully visible in the passage.; Execution status is machine-read from the filing and has not been checked against a signature page.

**Issue-level orientation**

- Cap amount: greater of a fixed sum and twelve months' payments: `mutual` — "equal to the greater of (i) five million dollars (US$5,000,000) or (ii) the amount of monies cumulatively paid ... for the twelve (12) month period immediately preceding the first notice of the event" Alignment: Matches the instruction for at least twelve months' fees with a fixed floor. It benefits the buyer most, because the supplier is the likelier defendant, but it applies to both sides.
- Confidentiality outside the cap: `mutual` — "Except for ... breach of a party’s obligations of confidentiality under Section 20" Alignment: Matches the preferred position on confidentiality.
- Indemnities and third-party IP outside the cap: `mixed` — "Supplier’s obligations in Section 19 (Indemnification) other than for Replacement Product Costs" and "violation or infringement by one party of the Intellectual Property of the other party or a third party" Alignment: Broadly supports an uncapped IP indemnity, but some indemnity obligations are pulled back under a limit.

### 2. SOAR AI, Inc. — Master Services Agreement

- **Section:** 9\. \| Limitation of Liability
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** State of New York
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1853070/000149315226053621/ex10-7.htm)
- **Span ID:** `span-fbb544e1c2cc00dc596f`

**Exact source quotation**

```text
Notwithstanding the foregoing, the limitations of liability contained in this Section 9 will not apply to liabilities that arise out
of or in connection with (i) a Party’s breach of its confidentiality obligations in this Agreement; (ii) claims for personal injury,
death, or damage to tangible property to the extent arising out of negligence or willful misconduct of the liable Party; (iii) Service
Provider’s breach of its obligations in Section 5 (Data Obligations and Security); (iv) Service Provider’s liability for
any Data Incident; (v) a Party’s indemnification obligations in this Agreement; (vi) a Party’s fraud, gross negligence, or
willful misconduct; (vii) [***]’ obligation to pay undisputed Service Provider Fees under this Agreement for Services which have
been actually provided; or (viii) a Party’s violation of applicable law.
```

**Why comparable:** A master services agreement in which one list takes nearly every category Customer has asked for outside the limits: confidentiality, the provider's data obligations, any data incident, indemnities, and gross negligence or willful misconduct. The two data items run against the service provider alone, which is the allocation Customer wants. The general cap in the same section is twelve months of amounts paid. The words "the limitations of liability contained in this Section 9" appear to lift the waiver of consequential damages as well as the cap, since both sit in that section, but the drafting leaves some room for argument.

**Material differences:** The list goes further than the instructions: it also uncaps any violation of applicable law, personal injury and property damage, and the customer's own duty to pay undisputed fees. The cap has no fixed floor. The customer's name and some other terms are redacted. "Data Incident" and the obligations in Section 5 are defined elsewhere and are not visible. Data restoration costs are not mentioned. Governing law is recorded as New York, as here.

**Confidence and caveats:** high — Check the definition of "Data Incident" and Section 5 in the full filing before borrowing the wording.; Filed very recently (November 2026) and partly redacted.; Execution status is machine-read from the filing and has not been checked against a signature page.

**Issue-level orientation**

- Data protection breach and data incidents uncapped: `favours_represented_party` — "(iii) Service Provider’s breach of its obligations in Section 5 (Data Obligations and Security); (iv) Service Provider’s liability for any Data Incident" Alignment: Delivers the preferred position, one way against the provider.
- Confidentiality uncapped: `mutual` — "(i) a Party’s breach of its confidentiality obligations in this Agreement" Alignment: Matches the preferred position; Customer is equally exposed for its own breach.
- Indemnities uncapped: `mutual` — "(v) a Party’s indemnification obligations in this Agreement" Alignment: Covers an IP indemnity, but also every other indemnity either party gives, including any given by Customer.
- Gross negligence and wilful misconduct uncapped: `mutual` — "(vi) a Party’s fraud, gross negligence, or willful misconduct" Alignment: Matches the preferred position.

### 3. LEVI STRAUSS & CO — Master Services Agreement

- **Section:** 27\.2 Direct Damages .
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** United States and the State of California
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/94845/000009484515000008/lvis11302014ex-1024.htm)
- **Span ID:** `span-433a0ef03daa1cad6cf2`

**Exact source quotation**

```text
For the purposes of this Agreement, the Parties agree that direct damages shall include the reasonable: (i) costs of reconstructing or reloading data (including such reconstruction costs as are allocated pursuant to Section 13.1 ); (ii) costs of implementing and performing work-arounds regarding a service failure; (iii) costs of replacing lost, stolen or damaged goods or materials; (iv) costs to procure replacement services from an alternate source as a result of a failure to perform, to the extent in excess of the applicable Charges; (v) overtime, straight time and other related expenses as a result of a failure to perform; (vi) payments or penalties imposed by a governmental or regulatory body as a result of a failure to comply; (vii) costs incurred by LS&Co. in transitioning the Services to another supplier or to LS&Co.’s internal staff in connection with LS&Co.’s termination of this Agreement in whole or in part in accordance with Section 23.4(a) ; and (viii) attorney’s fees.
```

**Why comparable:** This supports the point that the current clause directly contradicts. The parties agree that "direct damages shall include the reasonable ... costs of reconstructing or reloading data". It is a master services agreement governed by US law, and the opening words of the section make the supplier liable to the customer (Levi Strauss) for these losses. The next section also takes the supplier's obligations on the customer's data, expressly including certain reconstruction costs, outside the cap.

**Material differences:** Governing law is recorded as California, not New York. The list is wider than Customer's instruction: it also covers work-arounds, replacement services, overtime, regulatory penalties, transition costs and attorney's fees. The number of months in the general cap is redacted, so the passage does not help with the amount. Section 13.1, which allocates some reconstruction costs, is not visible.

**Confidence and caveats:** high — Check how New York law treats an agreed list of direct damages before relying on a California-law clause.; Filed in 2015 and partly redacted; read Section 13.1 in the full filing.; Execution status is machine-read from the filing and has not been checked against a signature page.

**Issue-level orientation**

- Data restoration costs are direct loss: `favours_represented_party` — "direct damages shall include the reasonable: (i) costs of reconstructing or reloading data" Alignment: Matches the instruction.
- Whether those costs sit under the cap: `mixed` — Section 27.2(b) caps "direct damages"; Section 27.3(d) lifts the cap for "Supplier obligations with respect to LS&Co. Data ... including such reconstruction costs as are allocated pursuant to Section 13.1" Alignment: At least as good as the instruction, which asks for recoverability and not for an uncapped amount.

## Drafting alternatives

### Preferred Position

Approach: keep the structure of Section 12 and turn 12.3 from a clause that closes the exceptions into one that lists them. Key wording: "The limitations and exclusions in this Section 12 do not apply to a party's liability for: (a) breach of Section 9 (Confidentiality); (b) in Supplier's case, breach of Section 10 (Data Protection); (c) in Supplier's case, its obligations under Section 11 (Indemnities) for third-party claims of infringement or misappropriation of intellectual property; or (d) gross negligence or wilful misconduct." The cap becomes the greater of \[US$ amount\] and twelve months' Fees, and data restoration costs are stated to be direct loss.

### Moderate Fallback

Approach: as the preferred position, but move confidentiality and data protection out of the unlimited list and under their own higher limit. Gross negligence, wilful misconduct and the IP indemnity stay unlimited. Key wording: "Supplier's total aggregate liability for breach of Section 9 (Confidentiality) and Section 10 (Data Protection) shall not exceed \[two (2)\] \[three (3)\] times the Fees paid and payable in the twelve (12) months immediately preceding the event giving rise to the claim. This limit is separate from the limit in Section 12.2 and is not reduced by claims under it." The multiple comes from the client's instruction; no selected precedent supports it.

### Minimal Amendment

Approach: three edits. (1) In 12.1, delete "or for any loss, corruption or destruction of data or the cost of restoring or recovering any data," and add at the end: "The reasonable cost of restoring lost or damaged data is a direct loss." (2) In 12.2, replace "three (3) months" with "twelve (12) months". (3) Replace 12.3 with: "The limitations and exclusions in this Section 12 do not apply to breach of Section 9 (Confidentiality) or Section 10 (Data Protection), to Supplier's indemnity for third-party intellectual property claims under Section 11, or to a party's gross negligence or wilful misconduct." This does not deliver the fixed floor.

## Redline

Your clause marked up to the proposed revision: <del>deleted</del>, <ins>added</ins>.

12\. LIMITATION OF LIABILITY

12.1 Exclusion of Certain Losses. <del>Neither</del><ins>Subject to Sections 12.3 and 12.4, neither</ins> party shall be liable to the other, whether in contract, tort (including negligence), breach of statutory duty or otherwise, for any indirect, incidental, special, consequential, exemplary or punitive loss or damage, or for any loss of profits, revenue, business, goodwill or anticipated savings, <del>or for any loss, corruption or destruction of data or the cost of restoring or recovering any data,</del> in each case arising out of or in connection with this Agreement, even if advised of the possibility of such loss.

12.2 Liability Cap. <ins>Subject to Section 12.3,</ins> Supplier's total aggregate liability arising out of or in connection with this Agreement, whether in contract, tort (including negligence), breach of statutory duty or otherwise, shall not exceed the <del>Fees actually paid</del><ins>greater of (a) \[US$ amount\] and (b) the Fees paid and payable</ins> by Customer to Supplier under this Agreement during the <del>three (3)</del><ins>twelve (12)</ins> months immediately preceding the event giving rise to the claim.

12.3 <del>Application.</del><ins>Exceptions.</ins> The limitations and exclusions in this Section 12 <ins>do not apply to a party's liability for: (a) breach of Section 9 (Confidentiality); (b) in Supplier's case, breach of Section 10 (Data Protection); (c) in Supplier's case, its obligations under Section 11 (Indemnities) for third-party claims of infringement or misappropriation of intellectual property; (d) gross negligence or wilful misconduct; or (e) fraud, or any other liability that cannot be limited or excluded under applicable law. Otherwise they</ins> apply to all claims, <del>including claims under Section 9 (Confidentiality), Section 10 (Data Protection) and Section 11 (Indemnities),</del> and apply notwithstanding any failure of essential purpose of any limited remedy.

<ins>12.4 Data Restoration Costs. The reasonable costs of restoring, recovering or recreating any \[Customer data\] that is lost, corrupted or destroyed, to the extent caused or contributed to by Supplier, are direct losses recoverable by Customer and are not excluded by Section 12.1. Unless Section 12.3 applies, they count towards the cap in Section 12.2.</ins>

## Proposed revision (clean)

```text
12. LIMITATION OF LIABILITY

12.1 Exclusion of Certain Losses. Subject to Sections 12.3 and 12.4, neither party shall be liable to the other, whether in contract, tort (including negligence), breach of statutory duty or otherwise, for any indirect, incidental, special, consequential, exemplary or punitive loss or damage, or for any loss of profits, revenue, business, goodwill or anticipated savings, in each case arising out of or in connection with this Agreement, even if advised of the possibility of such loss.

12.2 Liability Cap. Subject to Section 12.3, Supplier's total aggregate liability arising out of or in connection with this Agreement, whether in contract, tort (including negligence), breach of statutory duty or otherwise, shall not exceed the greater of (a) [US$ amount] and (b) the Fees paid and payable by Customer to Supplier under this Agreement during the twelve (12) months immediately preceding the event giving rise to the claim.

12.3 Exceptions. The limitations and exclusions in this Section 12 do not apply to a party's liability for: (a) breach of Section 9 (Confidentiality); (b) in Supplier's case, breach of Section 10 (Data Protection); (c) in Supplier's case, its obligations under Section 11 (Indemnities) for third-party claims of infringement or misappropriation of intellectual property; (d) gross negligence or wilful misconduct; or (e) fraud, or any other liability that cannot be limited or excluded under applicable law. Otherwise they apply to all claims, and apply notwithstanding any failure of essential purpose of any limited remedy.

12.4 Data Restoration Costs. The reasonable costs of restoring, recovering or recreating any [Customer data] that is lost, corrupted or destroyed, to the extent caused or contributed to by Supplier, are direct losses recoverable by Customer and are not excluded by Section 12.1. Unless Section 12.3 applies, they count towards the cap in Section 12.2.
```

## Drafting rationale

The existing structure is kept so that the changes are easy to follow and to negotiate. 12.3 follows the single list in the SOAR AI passage, cut back to the categories Customer asked for, with the data protection item running against Supplier alone as it does there. Fraud and liability that cannot lawfully be limited are added as conventional safeguards and should be confirmed. 12.4 follows the Levi Strauss passage in stating that the reasonable cost of restoring data is direct loss; it leaves that cost under the cap unless an exception applies. The "greater of" mechanism in 12.2 follows the SEALSQ passage. "Paid and payable" replaces "actually paid" so that late invoicing does not shrink the cap.

## Negotiation notes

Expect most resistance on unlimited liability for data protection. The fallback is a separate limit of two to three times annual Fees; a supplier may answer with something nearer the AssetMark agreement noted below, which sets eighteen months' charges for confidentiality and data breaches. Supplier may also ask for the cap to be mutual, and all three source agreements cap the customer's liability too, so they will not help Customer resist that. The fixed floor matters most in the first year, before twelve months of Fees have accrued.

The same comparison is in `redline.diff` for use with software.

## Human-review flags

- The AssetMark passage (section 17(c), recorded as New York law) has a separate limit for confidentiality and data breaches at eighteen months' charges, against twelve for other claims. That supports the structure of the fallback but is lower than the two to three times annual fees the client would accept. No passage shown supports that multiple.
- The governing law is New York. New York courts may decline to enforce a limit on liability for gross negligence or intentional wrongdoing whatever the clause says. A New York lawyer should confirm how that affects the exceptions in 12.3 and Supplier's likely response.
- The Aspen Insurance passage (section 22.4) also deems the cost of restoring lost data to be direct loss. It was not selected because it is recorded as governed by the law of England and Wales.
- Some passages shown go the other way on data: the Comscore agreement (section 11.04, recorded as New York law) treats lost data as an indirect loss, and the SEALSQ agreement itself lists loss of data as consequential. Expect Supplier to point to wording of that kind.
- Sections 9, 10 and 11 of the present agreement were not supplied. Check that Section 11 contains an IP indemnity from Supplier, and whether "Customer data" is a defined term.
- Exceptions (a) and (d) in 12.3 are mutual, so Customer also loses the protection of 12.1 for its own breach of confidence or gross negligence. Confirm the client accepts that.

## Limitations (as stated by the model)

This is machine-generated drafting support based on 24 passages from a limited library of public filings, not a survey of market practice and not legal advice. Metadata about each source is machine-read, and a lawyer must check the sources, the comparisons and the drafting before use.
