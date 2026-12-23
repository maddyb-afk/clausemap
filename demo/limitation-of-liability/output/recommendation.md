# ClauseMap recommendation

> Model-mediated analysis is provisional and requires lawyer review. Source quotations below were inserted from stored spans.

## Matter

- **Category:** limitation\_of\_liability
- **Represented party:** Customer
- **Commercial role:** customer
- **Governing law:** unknown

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

**Material differences:** It is a master purchase agreement for goods ("Products"), not a services agreement, and the machine-assigned type is equipment purchase. The cap is mutual ("a Party to the other Party"), and it is a single limit across this agreement and a second one (the "CSI Agreement"). The indemnity carve-out is qualified: Replacement Product Costs and the obligations in clause (ii) of Section 19.1 stay under a limit. Data protection, gross negligence and wilful misconduct are not named in the passage, and Section 22.3 of the same agreement excludes "loss of data" as a consequential loss. Governing law is recorded as New York.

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

**Material differences:** The list goes further than the instructions: it also uncaps any violation of applicable law, personal injury and property damage, and the customer's own duty to pay undisputed fees. The cap has no fixed floor. The customer's name and some other terms are redacted. "Data Incident" and the obligations in Section 5 are defined elsewhere and are not visible. Data restoration costs are not mentioned. Governing law is recorded as New York.

**Confidence and caveats:** high — Check the definition of "Data Incident" and Section 5 in the full filing before borrowing the wording.; Filed very recently (November 2026) and partly redacted.; Execution status is machine-read from the filing and has not been checked against a signature page.

**Issue-level orientation**

- Data protection breach and data incidents uncapped: `favours_represented_party` — "(iii) Service Provider’s breach of its obligations in Section 5 (Data Obligations and Security); (iv) Service Provider’s liability for any Data Incident" Alignment: Delivers the preferred position, one way against the provider.
- Confidentiality uncapped: `mutual` — "(i) a Party’s breach of its confidentiality obligations in this Agreement" Alignment: Matches the preferred position; Customer is equally exposed for its own breach.
- Indemnities uncapped: `mutual` — "(v) a Party’s indemnification obligations in this Agreement" Alignment: Covers an IP indemnity, but also every other indemnity either party gives, including any given by Customer.
- Gross negligence and wilful misconduct uncapped: `mutual` — "(vi) a Party’s fraud, gross negligence, or willful misconduct" Alignment: Matches the preferred position.

### 3. ASPEN INSURANCE HOLDINGS LTD — Master Services Agreement

- **Section:** 22\. LIMITATION OF LIABILITY AND INSURANCE
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** England and Wales
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1267395/000162828024015065/exhibit1016-fx1a2.htm)
- **Span ID:** `span-d3eaf1dd510d5f1cf7ce`

**Exact source quotation**

```text
22.4 The exclusions in clause 22.3 shall not exclude liability for the following heads of losses which the Parties agree shall be deemed to be direct losses or damages suffered by Aspen but subject to the other limitations of liability contained in this clause 22:

22.4.1 the costs of procuring and implementing an alternative to the Services provided (or not provided) by the Service Provider;

22.4.2 the cost of restoring lost or damaged data caused or contributed to by the Service Provider;
```

**Why comparable:** This supports the point that the current clause directly contradicts. The parties agree a list of losses that "shall be deemed to be direct losses", and "the cost of restoring lost or damaged data caused or contributed to by the Service Provider" is on it. It is a master services agreement and the list protects the customer (Aspen) alone. The surrounding clause is useful too: it leaves confidentiality and indemnity claims unlimited, and gives data protection breaches their own separate limit, which is the structure of Customer's fallback.

**Material differences:** The listed losses remain "subject to the other limitations of liability contained in this clause 22", so they are recoverable but still capped. The list is wider than Customer's instruction (replacement services, wasted wages, regulatory fines and work-arounds). The amounts of the general cap and the data protection cap are redacted, so it shows the structure and not a figure. The carve-out for misconduct is limited to "Wilful Abandonment"; gross negligence is not named in the passage. Governing law is recorded as England and Wales, where the line between direct and indirect loss is drawn by case law the present agreement may not share.

**Confidence and caveats:** high — If the present agreement is not governed by English law, check how that law treats an agreed list of direct losses.; The list has six items; only the opening words and the first two are quoted.; Execution status is machine-read from the filing and has not been checked against a signature page.

**Issue-level orientation**

- Data restoration costs are direct loss: `favours_represented_party` — "deemed to be direct losses or damages suffered by Aspen" and "the cost of restoring lost or damaged data caused or contributed to by the Service Provider" Alignment: Matches the instruction almost word for word.
- Whether those costs sit under the cap: `mixed` — "but subject to the other limitations of liability contained in this clause 22" Alignment: Recoverable up to the cap, unless the loss also falls within an uncapped category. The instruction asks for recoverability, not for an uncapped amount.

## Drafting alternatives

### Preferred Position

Approach: open Section 12 with a short list of liabilities that nothing in the Agreement limits, make the exclusion of indirect loss and the cap subject to it, state that data restoration costs are direct loss, and set the cap at the greater of a fixed sum and twelve months' Fees. Key wording: "Nothing in this Agreement limits or excludes a party's liability for: (a) breach of Section 9 (Confidentiality); (b) in Supplier's case, breach of Section 10 (Data Protection); (c) its indemnity for third-party intellectual property claims under Section 11; or (d) its gross negligence or wilful misconduct. Subject to that, Supplier's total aggregate liability shall not exceed the greater of \[amount\] and the Fees paid and payable in the twelve (12) months immediately preceding the event giving rise to the claim."

### Moderate Fallback

Approach: keep the twelve-month cap, the fixed floor and the data restoration wording, but move confidentiality and data protection out of the unlimited list and under their own higher limit. Gross negligence, wilful misconduct and the IP indemnity stay unlimited. Key wording: "Supplier's total aggregate liability for breach of Section 9 (Confidentiality) and Section 10 (Data Protection) shall not exceed \[two (2)\] \[three (3)\] times the Fees paid and payable in the twelve (12) months immediately preceding the event giving rise to the claim. This limit is separate from, and is not reduced by claims under, the limit in Section 12.4." The Aspen clause has a separate limit for data protection breaches, but its amount is redacted, so it supports the structure and not the multiple.

### Minimal Amendment

Approach: three edits that leave the structure alone. (1) In 12.1, delete "or for any loss, corruption or destruction of data or the cost of restoring or recovering any data," and add at the end: "The reasonable cost of restoring lost or damaged data is a direct loss." (2) In 12.2, replace "three (3) months" with "twelve (12) months". (3) Replace 12.3 with: "The limitations and exclusions in this Section 12 do not apply to breach of Section 9 (Confidentiality) or Section 10 (Data Protection), to Supplier's indemnity for third-party intellectual property claims under Section 11, or to a party's gross negligence or wilful misconduct." This does not deliver the fixed floor.

## Proposed revision

```text
12. LIMITATION OF LIABILITY

12.1 Liability That Is Not Limited. Nothing in this Agreement limits or excludes a party's liability for:
(a) breach of Section 9 (Confidentiality);
(b) in the case of Supplier, breach of Section 10 (Data Protection);
(c) in the case of Supplier, its obligations under Section 11 (Indemnities) in respect of third-party claims of infringement or misappropriation of intellectual property;
(d) its gross negligence or wilful misconduct; or
(e) fraud, or any other liability that cannot be limited or excluded under applicable law.

12.2 Exclusion of Certain Losses. Subject to Sections 12.1 and 12.3, neither party shall be liable to the other, whether in contract, tort (including negligence), breach of statutory duty or otherwise, for any indirect, incidental, special, consequential, exemplary or punitive loss or damage, or for any loss of profits, revenue, business, goodwill or anticipated savings, in each case arising out of or in connection with this Agreement, even if advised of the possibility of such loss.

12.3 Data Restoration Costs. The parties agree that the reasonable costs of restoring, recovering or recreating any [Customer data] that is lost, corrupted or destroyed, to the extent caused or contributed to by Supplier, are direct losses recoverable by Customer. Section 12.2 does not exclude them. Unless Section 12.1 applies, they count towards the cap in Section 12.4.

12.4 Liability Cap. Subject to Section 12.1, Supplier's total aggregate liability arising out of or in connection with this Agreement, whether in contract, tort (including negligence), breach of statutory duty or otherwise, shall not exceed the greater of:
(a) [currency and amount]; and
(b) the Fees paid and payable by Customer to Supplier under this Agreement for the twelve (12) months immediately preceding the event giving rise to the claim.

12.5 Application. Sections 12.2 and 12.4 apply notwithstanding any failure of essential purpose of any limited remedy.
```

## Drafting rationale

12\.1 follows the single list in the SOAR AI passage, cut back to the categories Customer asked for, with the data protection item running against Supplier alone as it does there. Fraud and liability that cannot lawfully be limited are added as conventional safeguards and should be confirmed. 12.3 follows the Aspen passage: it names the cost of restoring data, says it is direct loss, and leaves it under the cap unless an unlimited category applies. 12.4 follows the "greater of" mechanism in the SEALSQ passage, where the fixed sum is a stated figure. "Paid and payable" replaces "actually paid" so that late invoicing does not shrink the cap.

## Negotiation notes

Expect most resistance on unlimited liability for data protection. The fallback is a separate limit of two to three times annual Fees; the Aspen passage shows a customer and provider agreeing a separate limit for that risk, though not its size. Supplier may also ask for the cap to be mutual, and all three source agreements limit the customer's liability in some way (Aspen's own is limited to twelve months' Charges in clause 22.6, outside the words quoted), so they will not help Customer resist that. The fixed floor matters most in the first year, when twelve months of Fees have not yet accrued.

A mechanical comparison is provided in `redline.diff`.

## Human-review flags

- No passage shown sets a super-cap for confidentiality and data protection at two to three times annual fees with an agreed figure. The separate limits seen are redacted or cover something narrower, so the multiple in the fallback rests on the client's instruction alone.
- The Levi Strauss passage (section 27.2(a)) also lists the costs of reconstructing or reloading data as direct damages, under a master services agreement recorded as governed by California law. It was not selected because only three precedents are allowed; it is worth reading alongside the Aspen passage.
- Several passages shown go the other way and exclude loss or recovery of data (for example Kodiak AI section 24.1(d) and Intelimax Media section 10.2). Expect Supplier to point to wording of that kind.
- The governing law of the present agreement is unknown. The effect of an agreed list of direct losses, of "gross negligence" and of unlimited liability depends on it.
- Sections 9, 10 and 11 of the present agreement were not supplied. Check that Section 11 contains an IP indemnity from Supplier, and whether "Customer data" is a defined term.
- Carve-outs (a) and (d) in the proposed 12.1 are mutual, so Customer's own breach of confidence or gross negligence is also unlimited. Confirm the client accepts that.

## Limitations (as stated by the model)

This is machine-generated drafting support based on 24 passages from a limited library of public filings, not a survey of market practice and not legal advice. Metadata about each source is machine-read, and a lawyer must check the sources, the comparisons and the drafting before use.
