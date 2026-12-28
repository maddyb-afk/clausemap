# ClauseMap recommendation

> Model-mediated analysis is provisional and requires lawyer review. Source quotations below were inserted from stored spans.

## Matter

- **Category:** termination
- **Represented party:** Customer
- **Commercial role:** customer
- **Governing law:** Delaware

## Current provision

Section 14 is one-sided. Under 14.1 Supplier may walk away at any time on thirty days' notice. Under 14.2 Customer can leave only for a material breach that Supplier has failed to remedy for ninety days; it has no right to terminate for convenience and none on Supplier's insolvency. 14.3 makes all Fees for the rest of the term fall due on any termination, including one by Supplier under 14.1 or one caused by Supplier's breach, and says Fees are never refundable. 14.4 excludes any assistance after termination. None of the five points in the confirmed position is met.

**Input section:** 14\. TERM AND TERMINATION

```text
14. TERM AND TERMINATION

14.1 Termination by Supplier. Supplier may terminate this Agreement or any Statement of Work at any time, for any reason or no reason, on thirty (30) days' written notice to Customer.

14.2 Termination by Customer. Customer may terminate this Agreement only if Supplier commits a material breach of this Agreement and fails to remedy that breach within ninety (90) days after receiving written notice from Customer describing the breach in reasonable detail.

14.3 Effect of Termination. On any termination of this Agreement, all Fees for the remainder of the then-current term shall become immediately due and payable. Fees paid are non-refundable in all circumstances.

14.4 No Further Obligations. Supplier shall have no obligation to provide any Services or assistance to Customer after the effective date of termination.
```

## Confirmed position

- **Preferred outcome:** Customer may terminate for convenience on written notice; either party may terminate for the other's material breach not cured within thirty days; either party may terminate on the other's insolvency; Supplier provides transition assistance after termination; prepaid fees for the period after termination are refunded
- **Acceptable fallback:** termination for convenience only after an initial period, with fees payable through the notice period; transition assistance charged at Supplier's then-current rates

## Top precedents

### 1. Brag House Holdings, Inc. — Software As A Service (Saas) Agreement, Dated November 13, 2024, By And Between

- **Section:** 12\. Term and Termination.
- **Agreement type:** saas\_cloud\_data
- **Execution status:** appears\_executed\_unverified
- **Governing law:** State of Delaware
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1903595/000121390025003044/ea020493007ex10-14_brag.htm)
- **Span ID:** `span-94ec6099bb3914f12424`

**Exact source quotation**

```text
In addition to any other rights of termination granted to Customer under
this Agreement, Customer may terminate this Agreement:

i. | in whole or in part, upon providing sixty (60) days’ prior written notice to EVEMeta. In such event,
EVEMeta shall provide reasonable assistance to transition all Customer Data and ensure an orderly wind-down of services without additional
cost to Customer; or
```

**Why comparable:** A services agreement for a hosted service, recorded as governed by Delaware law, the law of this matter. It gives the customer alone a right to terminate on notice without cause, in whole or in part, and ties to that right a duty on the provider to help move the customer's data and wind the services down at no extra cost. Those are the first and fourth points of the position in one sentence.

**Material differences:** It is a software-as-a-service agreement, not a master services agreement with statements of work. The notice period is sixty days. The assistance is limited to moving Customer Data and an orderly wind-down; a later sub-clause of the same passage caps post-termination assistance at sixty days. Other parts of the passage refer to consideration paid in the customer's stock, so the fee arrangements differ from a fees-for-services deal. The same agreement's termination for cause, outside the quotation, is mutual with a thirty-day cure period and an insolvency trigger.

**Confidence and caveats:** medium — Execution status and governing law are machine-extracted and have not been checked against the signature page or the governing law clause.; The quotation is the first limb of a two-limb list; the second limb, which follows the closing "or", deals with service-level failures.

**Issue-level orientation**

- Termination for convenience: `favours_represented_party` — Customer may terminate this Agreement: i. \| in whole or in part, upon providing sixty (60) days’ prior written notice Alignment: Matches the first point: the customer may end the agreement on notice without cause. The right belongs to the customer only, and no initial period or termination charge is attached to it in the passage.
- Transition assistance on a convenience termination: `favours_represented_party` — EVEMeta shall provide reasonable assistance to transition all Customer Data and ensure an orderly wind-down of services without additional cost to Customer Alignment: Matches the fourth point and goes further than the fallback, because the assistance is free. Its scope is narrower than a full handover of services to a replacement provider.

### 2. ELLIE MAE INC — Savvis Master Services Agreement

- **Section:** not identified in the stored passage
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** State of New York
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1122388/000119312510102300/dex1012.htm)
- **Span ID:** `span-089d0f4a29a7055f90f2`

**Exact source quotation**

```text
Customer may terminate this Agreement
upon thirty (30) days notice in the event of a material breach of this Agreement by SAVVIS, if such breach is not cured within that period, and Customer will receive as a refund any prorated prepaid fees for Services not rendered by SAVVIS as a
result of termination. Customer may terminate this Agreement without early termination charges upon notice if SAVVIS becomes or is declared insolvent or bankrupt or is subject to any voluntary or involuntary petition related to its liquidation,
insolvency or for the appointment of a receiver or similar officer for it; provided that, if such petition is involuntary it is not withdrawn or dismissed.
```

**Why comparable:** A master services agreement for hosting services in which the customer may terminate for the provider's material breach if it is not cured within thirty days, receives a refund of prepaid fees for services not rendered, and may terminate without early termination charges if the provider becomes insolvent. It bears on the second, third and fifth points.

**Material differences:** Recorded as governed by New York law, not Delaware. The refund is tied to termination for the provider's breach; the passage gives no refund on other terminations. Later in the same passage, a customer that terminates without cause pays an early termination charge of fifty percent of the remaining monthly recurring charges, which cuts against the client's first point. The provider has matching rights to terminate for the customer's insolvency and uncured breach, in the sentence after the quotation. The passage also gives the customer a paid transition period of up to ninety days.

**Confidence and caveats:** medium — Execution status and governing law are machine-extracted and have not been checked against the signature page or the governing law clause.; The early termination charge later in the passage should not be carried over; it is the opposite of the position.; The thirty-day notice and the cure period run together in this wording: the notice period is the cure period.

**Issue-level orientation**

- Cure period for material breach: `favours_represented_party` — Customer may terminate this Agreement upon thirty (30) days notice in the event of a material breach of this Agreement by SAVVIS, if such breach is not cured within that period Alignment: Matches the thirty-day cure period in the position. The provider has the same right against the customer in the following sentence, so in substance the term is mutual.
- Refund of prepaid fees: `favours_represented_party` — Customer will receive as a refund any prorated prepaid fees for Services not rendered by SAVVIS as a result of termination Alignment: Supports a refund of prepaid fees, but only where the customer terminates for the provider's breach. The position asks for a refund on any termination.
- Termination on insolvency: `favours_represented_party` — Customer may terminate this Agreement without early termination charges upon notice if SAVVIS becomes or is declared insolvent or bankrupt or is subject to any voluntary or involuntary petition Alignment: Matches the third point, and adds that no early termination charge applies. An involuntary petition counts only if it is not withdrawn or dismissed.

### 3. Pelthos Therapeutics Inc. — Master Services Agreement

- **Section:** 12\.5 Effect of Termination .
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** State of Delaware
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1919246/000175392625001500/g084946_ex10-23.htm)
- **Span ID:** `span-8e0376bd60c190c96c8f`

**Exact source quotation**

```text
d. | Supplier
shall provide all reasonable assistance for further reasonable cost to the Applicable
Ligand Parties to facilitate the orderly transfer of the provision of Services to the
Applicable Ligand Parties or to enable a Third Party to commence the provision of all
or part of the Services.
```

**Why comparable:** A master services agreement recorded as governed by Delaware law. On termination or expiry for any reason, the supplier must help transfer the services to the customer or to a third party, and is paid for doing so. It is the passage shown that is closest to the fallback on transition assistance.

**Material differences:** The assistance is paid for at a "further reasonable cost", where the fallback speaks of Supplier's then-current rates and the preferred position does not mention a charge. No period is stated. The customer side is a defined group of companies, the "Applicable Ligand Parties". The quotation is one item in a list of consequences of termination, which applies whoever terminates and for whatever reason.

**Confidence and caveats:** medium — Execution status and governing law are machine-extracted and have not been checked against the signature page or the governing law clause.; The passage does not say how the reasonable cost is fixed or who decides it.

**Issue-level orientation**

- Transition assistance: `mixed` — Supplier shall provide all reasonable assistance for further reasonable cost ... to facilitate the orderly transfer of the provision of Services ... or to enable a Third Party to commence the provision of all or part of the Services Alignment: The duty applies on any termination and extends to a replacement provider, which is what the client wants. The supplier is paid, which fits the fallback more than the preferred position.

## Drafting alternatives

### Preferred Position

Give Customer a right to terminate on notice, make termination for cause mutual with a thirty-day cure period and an insolvency trigger, replace the acceleration of Fees with a refund of prepaid Fees, and add transition assistance. Key wording: "Customer may terminate this Agreement or any Statement of Work at any time, for any reason or no reason, on \[thirty (30)\] days' written notice. Either party may terminate this Agreement if the other party commits a material breach and fails to remedy it within thirty (30) days after written notice, or immediately if the other party becomes insolvent. On any termination Supplier shall refund all Fees paid in advance for any period after the effective date of termination, and shall for up to \[ninety (90)\] days give reasonable assistance to transfer the Services to Customer or a replacement provider."

### Moderate Fallback

Allow termination for convenience only after an initial period, with Fees payable through the notice period, and make transition assistance chargeable. Key wording: "After the first \[twelve (12)\] months of the term, Customer may terminate this Agreement or any Statement of Work for any reason on \[sixty (60)\] days' written notice, and shall pay the Fees for Services performed up to the effective date of termination. For up to \[ninety (90)\] days after termination Supplier shall, at Customer's request, give reasonable assistance to transfer the Services to Customer or a replacement provider, charged at Supplier's then-current rates."

### Minimal Amendment

Keep the structure and change the three terms that do most harm. In 14.2, delete "only" and replace ninety days with thirty. In 14.3, limit the acceleration of Fees to termination by Supplier for Customer's unremedied material breach, and add a refund where Customer terminates for Supplier's breach. Key wording for 14.3: "If Customer terminates this Agreement under Section 14.2, Supplier shall refund the Fees paid in advance for Services not performed as a result of termination."

## Redline

Your clause marked up to the proposed revision: <del>deleted</del>, <ins>added</ins>.

14\. TERM AND TERMINATION

14.1 Termination <del>by Supplier. Supplier</del><ins>for Convenience. Either party</ins> may terminate this Agreement or any Statement of Work at any time, for any reason or no reason, on <del>thirty (30)</del><ins>\[thirty (30)\]</ins> days' written notice to <del>Customer.</del><ins>the other party.</ins>

14.2 Termination <del>by Customer. Customer</del><ins>for Cause. Either party</ins> may terminate this Agreement <del>only if Supplier</del><ins>if the other party</ins> commits a material breach of this Agreement and fails to remedy that breach within <del>ninety (90)</del><ins>thirty (30)</ins> days after receiving written notice from <del>Customer</del><ins>the terminating party</ins> describing the breach in reasonable detail. <ins>Either party may terminate this Agreement immediately on written notice if the other party becomes insolvent, makes an assignment for the benefit of its creditors, has a receiver or trustee appointed over its assets, or becomes the subject of bankruptcy or insolvency proceedings that are not dismissed within \[sixty (60)\] days.</ins>

<del>14.3 Effect of Termination. On any termination of this Agreement, all Fees for the remainder of the then-current term shall become immediately due and payable. Fees paid are non-refundable in all circumstances.</del>

<del>14.4 No Further Obligations. Supplier shall have no obligation to provide any Services or assistance to Customer after the effective date of termination.</del><ins>14.3 Effect of Termination. On any termination of this Agreement, Customer shall pay the Fees for Services performed up to the effective date of termination, and Supplier shall refund to Customer within \[thirty (30)\] days all Fees paid in advance for any period after that date.</ins>

<ins>14.4 Transition Assistance. For up to \[ninety (90)\] days after the effective date of termination, Supplier shall, at Customer's written request, continue to provide the Services at the Fees then in effect and give reasonable assistance to transfer the Services and Customer's data to Customer or a replacement provider, at no additional charge.</ins>

## Proposed revision (clean)

```text
14. TERM AND TERMINATION

14.1 Termination for Convenience. Either party may terminate this Agreement or any Statement of Work at any time, for any reason or no reason, on [thirty (30)] days' written notice to the other party.

14.2 Termination for Cause. Either party may terminate this Agreement if the other party commits a material breach of this Agreement and fails to remedy that breach within thirty (30) days after receiving written notice from the terminating party describing the breach in reasonable detail. Either party may terminate this Agreement immediately on written notice if the other party becomes insolvent, makes an assignment for the benefit of its creditors, has a receiver or trustee appointed over its assets, or becomes the subject of bankruptcy or insolvency proceedings that are not dismissed within [sixty (60)] days.

14.3 Effect of Termination. On any termination of this Agreement, Customer shall pay the Fees for Services performed up to the effective date of termination, and Supplier shall refund to Customer within [thirty (30)] days all Fees paid in advance for any period after that date.

14.4 Transition Assistance. For up to [ninety (90)] days after the effective date of termination, Supplier shall, at Customer's written request, continue to provide the Services at the Fees then in effect and give reasonable assistance to transfer the Services and Customer's data to Customer or a replacement provider, at no additional charge.
```

## Drafting rationale

The revision keeps the four sub-clauses and changes what each does. 14.1 extends to Customer the right Supplier already has; the first precedent gives a customer a right to terminate on notice without cause under Delaware law. 14.2 becomes mutual, with the thirty-day cure period and the insolvency trigger found in the second precedent. 14.3 drops the acceleration of Fees and the bar on refunds and replaces them with payment up to termination and a refund of prepaid Fees, which the second precedent gives where the customer terminates for breach. 14.4 turns the exclusion of assistance into a duty, drawing on the first precedent for assistance without extra charge and on the third for its scope, which reaches a replacement provider.

## Negotiation notes

Supplier is likely to resist termination for convenience most strongly, and to ask for an initial period, a longer notice period or an early termination charge. The fallback concedes an initial period and Fees through the notice period; one passage shown charges half of the remaining monthly fees on a convenience termination, so expect that kind of counter-proposal and treat it as a different deal. On refunds, the passages shown tie the refund to termination for the supplier's breach, so a refund on every termination goes beyond them; if it is resisted, hold it at least for termination for Supplier's breach or insolvency and for termination by Supplier under 14.1. On transition, free assistance appears in the first precedent and paid assistance in the third; the fallback's then-current rates are a third formulation. The revision leaves Supplier's own right to terminate on thirty days' notice in place because the instructions do not address it.

The same comparison is in `redline.diff` for use with software.

## Human-review flags

- Supplier's right to terminate for convenience: the instructions say nothing about it. The revision keeps it and gives Customer the same right. A supplier that can leave on thirty days' notice may be a larger risk to Customer than any other term in the clause; the client should confirm whether it wants that right removed, lengthened or tied to transition assistance.
- Refund on every termination: no passage selected refunds prepaid fees on a termination for convenience. The second precedent, and one other passage shown (a subscription agreement with no governing law recorded), give the refund where the customer terminates for cause.
- Fallback, initial period: no passage selected limits termination for convenience to the time after an initial period. One other passage shown (recorded as New York law) lets either party terminate for any reason only after the first anniversary and only when no order form is in effect.
- Fallback, then-current rates: no passage shown charges transition assistance at the supplier's then-current rates. The third precedent uses "further reasonable cost".
- Insolvency: whether a right to terminate on the other party's bankruptcy can be exercised is a question of bankruptcy law that has not been considered here.
- Two precedents are recorded as governed by Delaware law and one by New York law. All three are recorded as appearing executed; none has been checked against its signature page.
- Figures in square brackets (notice period, dismissal period, refund period, transition period) are placeholders for the lawyer to settle.

## Limitations (as stated by the model)

This compares the clause with a small set of retrieved passages and offers generated drafting against the confirmed instructions. It is not legal advice, has not been reviewed by a lawyer, and says nothing about how often terms like these are agreed.
