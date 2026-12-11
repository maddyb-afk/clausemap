# ClauseMap recommendation

> Model-mediated analysis is provisional and requires lawyer review. Source quotations below were inserted from stored spans.

## Matter

- **Category:** limitation\_of\_liability
- **Represented party:** Customer
- **Commercial role:** customer
- **Governing law:** unknown

## Current provision

Section 12 is strongly Supplier-favourable. 12.1 is a mutual exclusion of indirect and consequential loss, but it also excludes loss of profits, revenue, business, goodwill and anticipated savings, and expressly excludes loss or corruption of data and the cost of restoring it. That last exclusion directly contradicts the Customer's instruction that restoration costs be recoverable as direct loss. 12.2 caps only Supplier's aggregate liability, at Fees actually paid in the three months before the event, with no monetary floor. As drafted, Customer's own liability is not capped, though Supplier may ask for mutuality once the clause is reopened. 12.3 applies the exclusions and cap to all claims, expressly including Confidentiality (Section 9), Data Protection (Section 10) and Indemnities (Section 11), and preserves them despite failure of essential purpose. There is no carve-out for gross negligence or wilful misconduct. On every point in the confirmed position (cap period, floor, carve-outs, data restoration) the clause is at the opposite end.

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

### 1. Inspirato Inc — Master Services Agreement

- **Section:** 17\. LIMITATION OF LIABILITY
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** State of New York
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1820566/000182056625000031/ispo-20241231x10kxexx1015.htm)
- **Span ID:** `span-a87e4a94b546a628b735`

**Exact source quotation**

```text
17.3 The limitations set forth in Sections 17.1 and 17.2 shall not apply with respect to any of the following: (i) damages occasioned by the fraud or gross negligence of Service Provider and claims that are the subject of indemnification pursuant to Article 16, which damages are uncapped; (ii) damages occasioned by a Party's breach of its obligations with respect to “Confidential Information” (excluding indemnification for such damages/claims) and damages occasioned by a Party's breach of its respective obligation under the Agreement to comply with Applicable Laws as set forth in Article 13, for which each Party’s liability shall be limited to an amount equal to Ten Million Dollars U.S. ($10,000,000) in the aggregate; and (iii) damages occasioned by the negligence of Service Provider (excluding indemnification for such damages/claims), for which Service Provider’s liability shall be limited to Ten Million Dollars U.S. ($10,000,000).
```

**Why comparable:** This is a filed master services agreement with a tiered structure close to the Customer's fallback. Section 17.2 sets a general cap of twelve months' charges. Section 17.3 then puts confidentiality and compliance-with-laws breaches under a separate, higher fixed cap, and leaves Service Provider's fraud or gross negligence and indemnified claims uncapped. The same carve-outs also lift the indirect-loss exclusion in 17.1. It is the only candidate showing a separate super-cap sitting alongside uncapped categories.

**Material differences:** The super-cap is a fixed dollar figure ($10,000,000), not a multiple of annual fees. Section 17.2 limits the general cap to twelve months' charges "not to exceed" $2,000,000, which is a ceiling and the opposite of the fixed floor the Customer wants. Data protection is not named; the nearest hook is breach of the obligation to comply with Applicable Laws under Article 13, which is not visible. Wilful misconduct is not listed (fraud and gross negligence are). The uncapped fraud and gross negligence carve-out runs one way against Service Provider, as does a $10,000,000 super-cap for Service Provider's ordinary negligence, which the Customer has not asked for. Governing law is recorded as New York; the present matter's law is unknown.

**Confidence and caveats:** medium — Execution status is machine-assigned as "appears executed" and is not verified against the signature page.; Governing law (New York) is machine-extracted and unverified.; The parties' roles cannot be confirmed from the passage. A "Capital One Confidential" footer suggests the paper originates with a party other than the filer (Inspirato), and it is not visible which party is Service Provider.; Article 16 (indemnification) and Article 13 (Applicable Laws) are not in the passage, so the scope of the uncapped indemnity and whether data protection falls within Article 13 cannot be confirmed.; Section 17.2 in the source is broken up by page-footer artefacts; I quoted 17.3 only.

**Issue-level orientation**

- General cap amount: `mixed` — Section 17.2 limits each Party's total liability to "a total of twelve (12) months’ charges), not to exceed Two Million Dollars U.S. ($2,000,000)", with proration in the first twelve months of a SOW. Alignment: The twelve-month measure matches the preferred cap period. The $2,000,000 figure is a ceiling, not a floor, and cuts against the fixed monetary floor; do not cite 17.2 for the floor.
- Super-cap for confidentiality and compliance with laws: `mutual` — "damages occasioned by a Party's breach of its obligations with respect to “Confidential Information” ... and ... to comply with Applicable Laws as set forth in Article 13, for which each Party’s liability shall be limited to ... ($10,000,000) in the aggregate" Alignment: This supports the fallback structure of a separate, higher cap for confidentiality breaches. It is a fixed sum, not 2-3x annual fees, and covers data protection only if Article 13 reaches it. It binds the customer equally.
- Uncapped fraud and gross negligence: `favours_represented_party` — "damages occasioned by the fraud or gross negligence of Service Provider ... which damages are uncapped" names Service Provider only. Alignment: Supports uncapped gross negligence on a one-way basis against the supplier-side party. Wilful misconduct is not mentioned and would need to be added.
- Indemnified claims and the cap: `unclear` — "claims that are the subject of indemnification pursuant to Article 16, which damages are uncapped"; Article 16 is not shown. Alignment: Indemnified claims sit outside both the general cap and the indirect-loss exclusion, which supports an uncapped IP indemnity in principle. It is not visible whether Article 16 contains an IP indemnity, who gives it, or whether settlement control is conditioned on consent.
- Carve-outs also lift the indirect-loss exclusion: `mixed` — "The limitations set forth in Sections 17.1 and 17.2 shall not apply with respect to any of the following" Alignment: This helps the Customer, because carved-out claims are not caught by the consequential-loss exclusion. For the mutual limb (ii) it equally exposes the Customer to indirect loss on its own confidentiality breach.

### 2. ArcherDX, Inc. — Master Services Agreement

- **Section:** 12 \| LIABILITY
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** Sweden
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1734551/000162828020009096/exhibit1015s-1.htm)
- **Span ID:** `span-8a974c12a06809930851`

**Exact source quotation**

```text
12.1 | No exclusion or limitation. Nothing in this Agreement limits or excludes the liability of either Party for:

12.1.1 | personal injury or death caused by its negligence;

12.1.2 | fraud or fraudulent misrepresentation;

12.1.3 | wilful misconduct;

12.1.4 | gross negligence;

Page | 18

Master Services Agreement

12.1.5 | breach of the confidentiality and data protection obligations set forth in this Agreement;

12.1.6 | any indemnity obligations set forth in this Agreement;
```

**Why comparable:** This filed master services agreement uses the same "Supplier" terminology and a clause architecture that maps directly onto the preferred position. A lead-in list of liabilities that nothing in the agreement limits or excludes expressly names wilful misconduct, gross negligence, breach of confidentiality and data protection obligations, and indemnity obligations. Both the excluded-loss clause (12.2) and the cap (12.3) are then made subject to that list. It is the only candidate that names data protection breach as unlimited.

**Material differences:** All carve-outs are mutual ("either Party"), so the customer-side party is equally exposed. The carve-out covers "any indemnity obligations", which is wider than an IP indemnity and would include any indemnities the Customer gives. The cap in 12.3 is "the total payable to the Supplier under this Agreement" per act or default, not a twelve-month measure, and has no fixed floor. Data restoration costs are not addressed. Governing law is recorded as Sweden. The list also includes items the Customer has not asked for (insured Loss, personal injury).

**Confidence and caveats:** medium — Execution status is unknown: the filing could not be classified. It may be used, but check the exhibit before citing it as a concluded deal.; Section 12.2 of the source refers to "SECTION \[11\]" in square brackets, which suggests the filed text may be a form or not fully finalised.; Governing law (Sweden) is machine-extracted and unverified, and may differ from the present matter's law, which is unknown.; The filing is partially redacted.; The quote includes a page-footer artefact ("Page \| 18 / Master Services Agreement") copied as it appears in the source.; The party roles and the definition of "Loss" are not visible in the passage.

**Issue-level orientation**

- Confidentiality and data protection breach uncapped: `mutual` — "Nothing in this Agreement limits or excludes the liability of either Party for ... breach of the confidentiality and data protection obligations set forth in this Agreement" Alignment: Directly supports the preferred position of an uncapped carve-out for confidentiality and data protection breach. It applies identically to the Customer's own breaches.
- Gross negligence and wilful misconduct uncapped: `mutual` — 12\.1.3 "wilful misconduct" and 12.1.4 "gross negligence" sit in the list of liabilities not limited or excluded for either Party. Alignment: Matches the preferred position and the fallback, on a mutual basis.
- Indemnities and the cap: `mutual` — 12\.1.6 "any indemnity obligations set forth in this Agreement"; 12.3 caps liability "Except for liability to which Section 12.1 applies". Alignment: Indemnities sit outside the cap, which supports an uncapped IP indemnity. The carve-out is not confined to IP and covers both parties' indemnities. Settlement control is not shown in the passage.
- Carve-outs override the excluded-loss clause: `mutual` — 12\.2: "EXCEPT FOR LIABILITY TO WHICH SECTION 12.1 APPLIES AND THIRD PARTY CLAIMS SUBJECT TO INDEMNIFICATION ... NEITHER PARTY SHALL BE LIABLE ... FOR ANY SPECIAL, INDIRECT, INCIDENTAL, CONSEQUENTIAL ... DAMAGES" Alignment: Useful mechanism: the carved-out liabilities escape the indirect-loss exclusion as well as the cap. The 12.2 list also omits loss of data, though it says nothing positive about restoration costs being direct loss.
- General cap amount: `mutual` — 12\.3: total liability "for any one Loss and for the total of all Losses arising from any one act or default ... shall not exceed a maximum aggregate amount equal to the total payable to the Supplier under this Agreement." Alignment: A whole-of-contract, per-act measure, not twelve months' fees, with no fixed floor. It may be higher or lower than the Customer's target depending on term; it does not support the floor.

### 3. Kodiak AI, Inc. — Master Services Agreement

- **Section:** 24\. Limitations of Liability .
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** State of New York
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1853138/000162828026054835/q226ex101xatlasamendedmsa.htm)
- **Span ID:** `span-9805accfe42a0d80a5b8`

**Exact source quotation**

```text
EXCEPT AS EXPRESSLY OTHERWISE PROVIDED IN SECTION 24.3, THE COLLECTIVE AGGREGATE LIABILITY OF EACH PARTY AND ITS LICENSORS TO THE OTHER PARTY, ARISING OUT OF OR RELATED TO THIS AGREEMENT, WHETHER ARISING UNDER OR RELATED TO BREACH OF CONTRACT, TORT (INCLUDING NEGLIGENCE), STRICT LIABILITY, OR ANY OTHER LEGAL OR EQUITABLE THEORY, SHALL BE UP TO BUT NOT EXCEED THE GREATER OF THE TOTAL AMOUNTS OF LICENSE FEES PAID UNDER THIS AGREEMENT IN THE [***] PERIOD PRECEDING THE EVENT GIVING RISE TO THE

31

CLAIM OR [***].
```

**Why comparable:** This is the only candidate with a "greater of" cap: fees for a look-back period or a second, alternative amount. That is the drafting mechanism for the Customer's fixed monetary floor. Section 24.3 of the same passage also shows a tiered structure. Listed sections, the Service Level Agreement obligations and gross negligence, willful misconduct or fraud are carved out of both the exclusion and the cap. Breach of one further section (17.7) is under a separate limit that is the greater of a redacted amount or required cyber insurance coverage.

**Material differences:** The look-back period and the alternative amount are both redacted, so the passage supports the mechanism only, not a twelve-month period or any figure; the redacted alternative limb may not even be a fixed sum. Although labelled a Master Services Agreement, the text is a technology licence (Licensor and Licensee, "LICENSE FEES", autonomous-driving software), not a conventional services deal. The cap is mutual. Section 24.1(d) excludes "LOSS, DAMAGE, CORRUPTION, OR RECOVERY OF DATA, OR BREACH OF DATA OR SYSTEM SECURITY", which cuts directly against the instruction on data restoration costs, subject to the 24.3 exceptions. The subject matter of Sections 17.1-17.7, 18 and 20-21 is not visible.

**Confidence and caveats:** low — The metadata classifies this as services / master services, but the text reads as a licence; I have gone by the text.; Both limbs of the "greater of" formula are partly redacted (\[\*\*\*\]).; Execution status is machine-assigned as "appears executed" and governing law as New York; neither is verified.; Do not assume Section 17.7 is a data security clause or that Sections 20-21 are indemnities; neither is shown.; The quote includes a stray page number ("31") copied as it appears in the source.

**Issue-level orientation**

- Cap with an alternative amount ("greater of"): `mutual` — "SHALL BE UP TO BUT NOT EXCEED THE GREATER OF THE TOTAL AMOUNTS OF LICENSE FEES PAID ... IN THE \[\*\*\*\] PERIOD ... OR \[\*\*\*\]", applying to "EACH PARTY". Alignment: Supports the structure of a fee-based cap with an alternative minimum. It does not support any period or amount, and it applies equally to the licensee-side party.
- Carve-outs from cap and exclusion: `mutual` — 24\.3: "The exclusions and limitations in Sections 24.1 and 24.2 do not apply with respect to breach of Sections 17.1-17.6; 18; either Party’s obligations under Sections 20-21; ... or in the case of a Party’s gross negligence, willful misconduct, or fraud." Alignment: Supports uncapped gross negligence and wilful misconduct. Whether the listed sections cover confidentiality, data protection or IP indemnity cannot be determined from the passage.
- Separate super-cap tied to insurance: `mutual` — 24\.3: breach of Section 17.7 "shall be subject to a limitation of liability up to the greater of: (a) \[\*\*\*\] or (b) the amount of cyber insurance coverage the breaching Party is contractually required to maintain". Alignment: An alternative way to size the fallback super-cap, by reference to required cyber cover instead of a fee multiple. The subject of Section 17.7 is not visible.
- Data loss and recovery excluded: `favours_counterparty` — 24\.1(d): no liability for "LOSS, DAMAGE, CORRUPTION, OR RECOVERY OF DATA, OR BREACH OF DATA OR SYSTEM SECURITY". Alignment: Contrary to the instruction that data restoration costs be recoverable as direct loss. Although mutual on its face, it bears on the party whose data is held. Shown as a trap, not as support.
- Indemnity and the cap: `unclear` — 24\.3 disapplies the cap for "either Party’s obligations under Sections 20-21", which are not shown. Alignment: If Sections 20-21 are the indemnities they sit outside the cap, but this cannot be confirmed. Settlement control is not visible.

## Drafting alternatives

### Preferred Position

Approach: restructure Section 12 so that a lead-in list of unlimited liabilities overrides both the excluded-loss clause and the cap. Delete data loss and restoration from the exclusion and state that restoration costs are direct loss. Move the cap to the greater of twelve months' Fees and a fixed sum. Key wording: "Nothing in this Agreement limits or excludes a party's liability for: (a) breach of Section 9 (Confidentiality); (b) breach of Section 10 (Data Protection); (c) Supplier's indemnification obligations under \[Section 11.\[●\]\] in respect of intellectual property infringement; (d) gross negligence or wilful misconduct; or (e) fraud. Subject to the foregoing, Supplier's total aggregate liability arising out of or in connection with this Agreement shall not exceed the greater of (i) the Fees paid or payable in the twelve (12) months immediately preceding the event giving rise to the claim and (ii) \[amount\]. The reasonable costs of restoring, recovering or recreating lost, corrupted or destroyed data shall be direct losses recoverable by Customer and shall not be excluded by Section 12.2."

### Moderate Fallback

Approach: keep the twelve-month general cap with a floor and the data restoration wording. Move confidentiality and data protection breaches out of the unlimited list into a separate super-cap that does not erode the general cap. Gross negligence, wilful misconduct, fraud and the IP indemnity stay unlimited. Key wording: "Supplier's total aggregate liability for breach of Section 9 (Confidentiality) and Section 10 (Data Protection) shall not exceed \[two (2)\] \[three (3)\] times the Fees paid or payable in the twelve (12) months immediately preceding the event giving rise to the claim \[or, if greater, \[amount\]\] (the "Enhanced Cap"). The Enhanced Cap is separate from and additional to the cap in Section 12.4, and the exclusions in Section 12.2 shall not apply to liability falling within the Enhanced Cap. Nothing in this Agreement limits or excludes a party's liability for gross negligence, wilful misconduct or fraud, or Supplier's liability under \[Section 11.\[●\]\] (intellectual property indemnity)."

### Minimal Amendment

Approach: three targeted edits to the existing text, leaving its structure intact. (1) In 12.1, delete "or for any loss, corruption or destruction of data or the cost of restoring or recovering any data,". (2) In 12.2, replace "three (3) months" with "twelve (12) months". (3) Replace 12.3 with: "The limitations and exclusions in this Section 12 shall not apply to liability arising from breach of Section 9 (Confidentiality) or Section 10 (Data Protection), Supplier's obligations under \[Section 11.\[●\]\] (intellectual property indemnity), or a party's gross negligence or wilful misconduct." This does not deliver the floor or an express statement that restoration costs are direct loss. If only one edit is achievable, edit (3) is the most valuable.

## Proposed revision

```text
12. LIMITATION OF LIABILITY

12.1 Unlimited Liabilities. Nothing in this Agreement limits or excludes the liability of either party for: (a) breach of Section 9 (Confidentiality); (b) breach of Section 10 (Data Protection); (c) in the case of Supplier, its indemnification obligations under [Section 11.[●] (intellectual property indemnity)]; (d) gross negligence or wilful misconduct; (e) fraud or fraudulent misrepresentation; or (f) any liability that cannot be limited or excluded under applicable law.

12.2 Exclusion of Certain Losses. Subject to Sections 12.1 and 12.3, neither party shall be liable to the other, whether in contract, tort (including negligence), breach of statutory duty or otherwise, for any indirect, incidental, special, consequential, exemplary or punitive loss or damage, or for any loss of profits, revenue, business, goodwill or anticipated savings, in each case arising out of or in connection with this Agreement.

12.3 Recoverable Losses. Notwithstanding Section 12.2, the reasonable costs incurred by or on behalf of Customer in restoring, recovering or recreating any [Customer data] that is lost, corrupted or destroyed as a result of Supplier's breach of this Agreement or negligence shall be direct losses recoverable by Customer, subject (where Section 12.1 does not apply) to the cap in Section 12.4.

12.4 Liability Cap. Subject to Section 12.1, Supplier's total aggregate liability arising out of or in connection with this Agreement, whether in contract, tort (including negligence), breach of statutory duty or otherwise, shall not exceed the greater of: (a) the Fees paid or payable by Customer to Supplier under this Agreement during the twelve (12) months immediately preceding the event giving rise to the claim [or, where that event occurs during the first twelve (12) months of this Agreement, the Fees payable for the first twelve (12) months]; and (b) [amount].

12.5 Application. Liability to which Section 12.1 applies shall not count towards, or reduce the amount available under, the cap in Section 12.4. [Service credits paid or credited under this Agreement shall not count towards that cap.]
```

## Drafting rationale

The structure follows the ArcherDX passage: a lead-in list of liabilities that nothing in the agreement limits, with the excluded-loss clause and the cap both made subject to it. That removes confidentiality, data protection, IP indemnity and gross negligence or wilful misconduct from the cap and from the indirect-loss exclusion in one step. This matters because much of the loss from a data or confidentiality breach is likely to be argued as consequential. The "greater of" formula in 12.4 implements the fixed floor using the mechanism seen in the Kodiak passage. 12.3 is my own drafting with no retrieved support; it removes the current exclusion of data loss and restoration costs and states the positive position instructed. The IP indemnity carve-out is confined to Supplier, as instructed, so that any Customer indemnities under Section 11 are not swept in. The first-year gloss and the service-credit sentence are bracketed as optional because they go beyond the confirmed instructions. Current 12.3's "failure of essential purpose" language and its express extension of the limits to Sections 9, 10 and 11 are deleted. "Paid or payable" replaces "actually paid" so the cap is not reduced by withheld or disputed Fees.

## Negotiation notes

The current clause caps only Supplier's liability, and this revision keeps the cap one-way. Expect Supplier to ask for a mutual cap in exchange for movement; the three selected precedents are all mutual on the cap, so they will not help resist that. The carve-outs in 12.1(a), (b), (d) and (e) are drafted mutually, consistent with the precedents. This means Customer's own confidentiality or data protection breach is also outside the indirect-loss exclusion; confirm the client accepts that or make them one-way. If Supplier resists unlimited liability for confidentiality and data protection, move to the fallback super-cap of 2-3x annual Fees. The Inspirato passage shows a higher separate cap for confidentiality alongside uncapped gross negligence and indemnities, and the Kodiak passage shows a super-cap sized by reference to required cyber insurance, which could be offered as an alternative measure. Do not cite Inspirato 17.2 for the floor: its $2,000,000 figure is a ceiling. Expect Supplier to point to exclusions of data loss in other agreements (the Kodiak passage itself contains one). The response is that restoration cost is the foreseeable, direct result of a failure to safeguard data. Keep 12.3 separate from the Section 10 carve-out, so that restoration costs remain recoverable under the general cap even if the unlimited or super-capped treatment is traded.

A mechanical comparison is provided in `redline.diff`.

## Human-review flags

- No retrieved passage supports treating data restoration costs as direct loss; several candidates expressly exclude data loss or recovery (including the Kodiak passage at 24.1(d)). Section 12.3 of the revision is unsupported drafting.
- No retrieved passage shows a fixed monetary floor with a visible figure or a visible twelve-month period in the same formula. The Kodiak "greater of" limbs are redacted, and the second limb may not be a fixed sum.
- No selected passage names an IP indemnity specifically. ArcherDX and Inspirato carve out indemnities generally, and the indemnity articles themselves are not visible. Settlement-control terms could not be assessed.
- Section 11 (Indemnities) of the present agreement was not supplied. Confirm the sub-clause containing the IP indemnity, and whether Customer gives any indemnities that should stay outside 12.1(c).
- Sections 9 and 10 were not supplied. Confirm that "breach of Section 10" captures the intended data protection exposure (including regulatory fines, notification costs and third-party claims) and whether a defined term for Customer data exists for 12.3.
- Governing law is unknown. The meaning and effect of "gross negligence" and "wilful misconduct", the treatment of loss of profits as direct or indirect loss, and any statutory controls on limitation clauses vary by jurisdiction and must be checked once the law is confirmed. The precedents are recorded as New York and Swedish law, on unverified metadata.
- Execution status, governing law and agreement type for all three precedents are machine-extracted and unverified. ArcherDX is of unknown execution status and contains a bracketed cross-reference. Kodiak is labelled a services agreement but reads as a technology licence. The Inspirato party roles are not visible.
- Mutuality: confirm whether the client wants the 12.1 carve-outs to be mutual or Supplier-only, and its position if Supplier seeks a mutual cap.
- Deleting the "failure of essential purpose" wording and switching to "paid or payable" are changes beyond the stated instructions; confirm they are wanted.
- Check whether the Agreement contains other limiting provisions (exclusive remedies, service credit regimes, claim periods, warranty disclaimers) that would undercut the revised Section 12.

## Limitations (as stated by the model)

This analysis rests solely on the twelve retrieved passages and the clause as supplied, without sight of the rest of either the precedent agreements or the present Agreement. It is not evidence of market practice or advice on the effect of any wording under a particular governing law. All drafting is generated text for the lawyer's review, not quotation from any source.
