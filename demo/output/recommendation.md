# ClauseMap recommendation

> Model-mediated analysis is provisional and requires lawyer review. Source quotations below were inserted from stored spans.

## Matter

- **Category:** assignment
- **Represented party:** Customer
- **Commercial role:** customer
- **Governing law:** unknown

## Current provision

Customer requires Supplier consent for every assignment, while Supplier may assign to an affiliate or successor without Customer consent. The provision is asymmetric, although any permitted assignee must assume the transferor's obligations.

**Input section:** 9\. ASSIGNMENT

```text
9. ASSIGNMENT

Customer may not assign this Agreement without Supplier's prior written consent. Supplier may assign this Agreement to any affiliate or successor without Customer's consent. Any permitted assignee must assume the assigning party's obligations.
```

## Confirmed position

- **Preferred outcome:** permit assignment to affiliates and transaction successors without consent
- **Acceptable fallback:** consent not unreasonably withheld, conditioned, or delayed

## Top precedents

### 1. Twilio — Terms of Service

- **Section:** 9\. General
- **Agreement type:** online\_service\_terms
- **Execution status:** not\_applicable\_standard\_terms
- **Governing law:** unknown
- **Public source:** [canonical page](https://www.twilio.com/en-us/legal/tos)
- **Span ID:** `span-bbadf34308a8630cfc3b`

**Exact source quotation**

```text
Notwithstanding the foregoing, either party may assign this Agreement or any applicable Order Form(s), in whole or in part, without consent to (a) a successor to all or part of its assets or business or (b) an Affiliate.
```

**Why comparable:** The source is a technology-services customer agreement and addresses the same consent, affiliate-transfer, and transaction-successor issues.

**Material differences:** It is a provider's standard online agreement rather than evidence of an executed negotiated deal, and the stored governing-law metadata is unknown.

**Confidence and caveats:** medium — Standard online terms, not an executed negotiated agreement.; Agreement metadata and clause classification are not lawyer-validated.

**Issue-level orientation**

- consent rule: `mutual` — The source requires the other party's consent for either party's transfer. Alignment: Partly aligns because consent may not be unreasonably withheld or delayed.
- affiliate and successor exception: `mutual` — Either party may transfer to an affiliate or qualifying business successor without consent. Alignment: Aligns with the requested customer exception.

### 2. Slack — User Terms of Service

- **Section:** Assignment
- **Agreement type:** online\_service\_terms
- **Execution status:** not\_applicable\_standard\_terms
- **Governing law:** unknown
- **Public source:** [canonical page](https://slack.com/terms-of-service/user)
- **Span ID:** `span-f5441f6f5059ed0f3ee7`

**Exact source quotation**

```text
You may not assign any of your rights or delegate your obligations under these User Terms, including the acceptable use policy , whether by operation of law or otherwise, without the prior written consent of us (not to be unreasonably withheld).
```

**Why comparable:** The source is a technology-service user agreement containing an express consent standard and provider affiliate/successor exceptions.

**Material differences:** The provision remains asymmetric: the user needs consent while the provider receives broader exceptions. It is standard online terms rather than a negotiated instrument.

**Confidence and caveats:** low — Standard user terms have a different bargaining context from an executed bilateral services agreement.; The quotation covers the consent standard; the surrounding stored span is needed for the provider exceptions.

**Issue-level orientation**

- customer consent standard: `mixed` — Assignment still requires consent, but that consent may not be unreasonably withheld. Alignment: Matches the acceptable fallback but not the preferred no-consent exception.
- affiliate and successor exception: `favours_counterparty` — Only the service provider receives express affiliate and transaction exceptions in the source span. Alignment: Does not align with the requested customer exception.

### 3. Zoom — Terms of Service

- **Section:** 33\. MISCELLANEOUS
- **Agreement type:** online\_service\_terms
- **Execution status:** not\_applicable\_standard\_terms
- **Governing law:** unknown
- **Public source:** [canonical page](https://explore.zoom.us/en/terms/)
- **Span ID:** `span-746f5f00218b99d39ae9`

**Exact source quotation**

```text
You may not assign your rights or transfer any of your obligations under this Agreement without our prior express written consent.
```

**Why comparable:** The source is technology-service standard terms addressing assignment consent and provider affiliate/successor transfers.

**Material differences:** The user consent standard is absolute in the quoted text, while the provider can transfer in listed circumstances. It is not an executed negotiated agreement.

**Confidence and caveats:** low — The orientation is materially adverse to the represented customer.; Agreement metadata and clause classification are not lawyer-validated.

**Issue-level orientation**

- customer consent rule: `favours_counterparty` — The user may not assign without the provider's prior express written consent and no reasonableness standard is stated. Alignment: Does not meet the preferred position or fallback.
- provider affiliate and successor exception: `favours_counterparty` — The provider receives unilateral affiliate and transaction exceptions in the stored span. Alignment: Does not provide the requested reciprocal customer right.

## Drafting alternatives

### Preferred Position

Either party may assign this Agreement without the other party's consent to an Affiliate or to a successor in connection with a merger, reorganization, change of control, or sale of all or substantially all of the assigning party's business or assets to which this Agreement relates, provided the assignee assumes the assigning party's obligations in writing. Any other assignment requires the other party's prior written consent, not to be unreasonably withheld, conditioned, or delayed.

### Moderate Fallback

Customer may assign this Agreement to an Affiliate or a successor to substantially all of the business or assets to which this Agreement relates with prior written notice to Supplier, provided the assignee assumes Customer's obligations. Any other assignment requires Supplier's prior written consent, not to be unreasonably withheld, conditioned, or delayed.

### Minimal Amendment

Customer may not assign this Agreement without Supplier's prior written consent, which consent will not be unreasonably withheld, conditioned, or delayed.

## Redline

Your clause marked up to the proposed revision: <del>deleted</del>, <ins>added</ins>.

9\. ASSIGNMENT

<del>Customer may not assign this Agreement without Supplier's prior written consent. Supplier may assign this Agreement to any affiliate or successor without Customer's consent. Any permitted assignee must assume the assigning party's obligations.</del><ins>Either party may assign this Agreement without the other party's consent to an affiliate or to a successor in connection with a merger, reorganization, change of control, or sale of all or substantially all of the assigning party's business or assets to which this Agreement relates, provided the assignee assumes the assigning party's obligations in writing. Any other assignment requires the other party's prior written consent, not to be unreasonably withheld, conditioned, or delayed.</ins>

## Proposed revision (clean)

```text
9. ASSIGNMENT

Either party may assign this Agreement without the other party's consent to an affiliate or to a successor in connection with a merger, reorganization, change of control, or sale of all or substantially all of the assigning party's business or assets to which this Agreement relates, provided the assignee assumes the assigning party's obligations in writing. Any other assignment requires the other party's prior written consent, not to be unreasonably withheld, conditioned, or delayed.
```

## Drafting rationale

The proposal makes the transfer rule mutual, adds the confirmed affiliate and transaction-successor exceptions, preserves an assumption-of-obligations safeguard, and applies the confirmed reasonableness fallback to other transfers.

## Negotiation notes

Present the change as parity rather than unrestricted transfer: internal reorganizations and business-successor transactions should not require consent when the assignee assumes the contract; consent remains for unrelated transfers and cannot be unreasonably withheld, conditioned, or delayed.

The same comparison is in `redline.diff` for use with software.

## Human-review flags

- Confirm whether Affiliate, change of control, and relevant assets are defined elsewhere in the agreement.
- Confirm whether assignment should require advance notice and whether Supplier should remain liable after transfer.
- All retrieved precedents are standard online terms, not executed negotiated agreements.
- Governing-law comparability was not assessed because the stored source metadata is unknown.
- Orientation and drafting analysis are machine-generated and have not been lawyer-validated.

## Limitations (as stated by the model)

This demonstration uses a fictional input and three public standard online terms. It is source-grounded negotiation support, not legal advice, an enforceability opinion, evidence of negotiated market practice, or a substitute for review of the full agreements and governing law.
