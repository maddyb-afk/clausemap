# ClauseMap recommendation

> Model-mediated analysis is provisional and requires lawyer review. Source quotations below were inserted from stored spans.

## Matter

- **Category:** data\_privacy
- **Represented party:** Customer
- **Commercial role:** customer
- **Governing law:** New York

## Current provision

Section 10 gives Customer very little. 10.1 commits Supplier only to the privacy laws that apply to it as a provider; there is no security standard. 10.2 lets Supplier use Customer Data, including personal information, for its own business purposes. 10.3 requires notice of a security breach only where and when the law requires it, and puts every notification and every cost on Customer, whoever caused the breach. 10.4 lets Supplier keep Customer Data after the Agreement ends. There is no security program, no audit right and no duty to return or delete. None of the points in the confirmed position is met.

**Input section:** 10\. DATA PROTECTION

```text
10. DATA PROTECTION

10.1 Compliance. Supplier shall comply with the privacy laws that apply to it as a provider of the Services.

10.2 Use of Customer Data. Supplier may use Customer Data, including any personal information contained in it, to provide the Services and for its other business purposes, including developing and improving its products and services.

10.3 Security Incidents. Supplier shall notify Customer of a security breach affecting Customer Data where and when notification is required by applicable law. Customer shall be responsible for all notifications to individuals and regulators and for all costs arising from a security breach.

10.4 Retention. Supplier may retain Customer Data after termination or expiry of this Agreement in accordance with its standard retention practices.
```

## Confirmed position

- **Preferred outcome:** Supplier notifies Customer promptly, within a fixed number of hours, of any security breach affecting Customer Data; Supplier pays the costs of notifying individuals, credit monitoring and remediation; Supplier maintains a written information security program; Customer may audit Supplier's security; Supplier uses Customer Data only to provide the Services and returns or deletes it at the end of the agreement
- **Acceptable fallback:** notice without undue delay; Supplier bears breach costs only where the breach results from its failure to comply with the agreement; audit satisfied by an annual independent security report

## Top precedents

### 1. iShares Bitcoin Premium Income ETF — Master Services Agreement

- **Section:** 13\.2 \| Data Safeguards and Security.
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** State of New York
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/2089969/000143774926027004/ex_992013.htm)
- **Span ID:** `span-e7859464e3b990eee24e`

**Exact source quotation**

```text
Provider shall reimburse BFA for all Notification Related Costs incurred by BFA arising out of or in connection with any such Data Security Breach resulting in a requirement for legally required notifications (as determined in accordance with the previous sentence). “ Notification Related Costs ” shall include, but are not limited to, BFA’s internal and external costs associated with addressing and responding to the Data Security Breach, including: (A) preparation and mailing or other transmission of legally required notifications; (B) preparation and mailing or other transmission of such other communications to customers, agents or others as BFA deems reasonably appropriate; (C) establishment of a call center or other communications procedures in response to such Data Security Breach ( e.g. , customer service FAQs, talking points and training); (D) public relations and other similar crisis management services; (E) legal and accounting fees and expenses associated with BFA’s investigation of and response to such event; and (F) costs for commercially reasonable credit reporting services that are associated with legally required notifications or are advisable under the circumstances.
```

**Why comparable:** A master services agreement recorded as governed by New York law, the law of this matter, in which the provider reimburses the customer (defined as BFA) for the costs of responding to a data security breach. The list of costs is the most detailed shown: notifications, a call centre, crisis communications, legal and accounting fees and credit reporting services. Just before the quotation the customer is given the final decision on whether to notify. It bears on the cost points of the position.

**Material differences:** The reimbursement is triggered by a breach that results in legally required notifications, although the sentence before the quotation widens what counts as legally required. The customer appears to be a financial services business with its own notification policies. The sentence after the quotation, on notice within forty-eight hours, is worded so that it seems to apply only to breaches not caused by the provider and leaves charges to be agreed; I have not relied on it. The opening of the clause, including the definition of a Data Security Breach, is not in the passage.

**Confidence and caveats:** medium — Execution status and governing law are machine-extracted and have not been checked against the signature page or the governing law clause. The filing is partially redacted.; Whether these costs sit under a limitation of liability cannot be seen from the passage.; The definition of "Data Security Breach" is outside the passage, so it is not clear whether the reimbursement depends on the provider's fault.; Source span is not tagged as a data\_privacy search candidate; confirm the clause category.

**Issue-level orientation**

- Who pays the cost of notifying individuals: `favours_represented_party` — Provider shall reimburse BFA for all Notification Related Costs incurred by BFA arising out of or in connection with any such Data Security Breach resulting in a requirement for legally required notifications Alignment: Matches the instruction that Supplier pays the costs of notifying individuals. The customer sends the notices and is reimbursed, where clause 10.3 leaves both the task and the cost with Customer.
- Credit monitoring and other remediation costs: `favours_represented_party` — include, but are not limited to, BFA’s internal and external costs associated with addressing and responding to the Data Security Breach, including ... (C) establishment of a call center ... (F) costs for commercially reasonable credit reporting services Alignment: Covers credit services and remediation and goes further than the position, reaching internal costs, public relations and legal fees. The list is open-ended.
- Relationship to any liability cap: `unclear` — The passage does not refer to a limitation of liability. Alignment: It cannot be told from the passage whether the reimbursement sits under a general cap, under a separate cap or outside any cap.

### 2. SOAR AI, Inc. — Master Services Agreement

- **Section:** 5\. \| Data Obligations and Security
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** State of New York
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1853070/000149315226053621/ex10-7.htm)
- **Span ID:** `span-be4a39f5a89c85c4b62a`

**Exact source quotation**

```text
Service Provider will only process Personal Data within
the [***] Data: (i) for the sole and specific purpose of providing the Services, or otherwise as instructed by [***] in writing; (ii) as
expressly permitted by this Agreement; or (iii) as required by law or regulation. Service Provider is prohibited from “selling”
(as defined by the CCPA) or sharing Personal Data for any purpose, using or disclosing the Personal Data outside the direct business
relationship with [***], or combining Personal Data received from [***] with data from other sources.
```

**Why comparable:** A master services agreement recorded as governed by New York law in which the service provider may process the customer's personal data only to provide the Services or on the customer's written instructions, and may not sell it, use it outside the relationship or combine it with other data. It is the opposite of clause 10.2 and bears on the use limitation in the last point of the position. The customer's name is redacted in the filing.

**Material differences:** The restriction applies to personal data within the customer's data, not to all customer data. It refers to a California statute for the meaning of "selling" although the agreement is recorded as governed by New York law. There are two exceptions: processing expressly permitted by the agreement and processing required by law. The quotation says nothing about return or deletion at the end. Later in the same passage the provider must notify the customer of a data incident promptly and in all events within one hour of discovery, and commits to minimum technical and organisational measures set out in an exhibit.

**Confidence and caveats:** medium — Execution status and governing law are machine-extracted and have not been checked against the signature page or the governing law clause. The filing is partially redacted.; The redaction marks \[\*\*\*\] in the quotation stand for the customer's name.; The passage does not show what the agreement "expressly permits", so the width of that exception is unknown.

**Issue-level orientation**

- Purpose limitation: `favours_represented_party` — Service Provider will only process Personal Data within the \[\*\*\*\] Data: (i) for the sole and specific purpose of providing the Services, or otherwise as instructed by \[\*\*\*\] in writing Alignment: Matches the instruction that Supplier uses Customer Data only to provide the Services. Limited to personal data.
- No sale, outside use or combination: `favours_represented_party` — Service Provider is prohibited from “selling” (as defined by the CCPA) or sharing Personal Data for any purpose, using or disclosing the Personal Data outside the direct business relationship with \[\*\*\*\], or combining Personal Data received from \[\*\*\*\] with data from other sources Alignment: Goes further than the position by naming the uses that are barred. It would rule out the product development use that clause 10.2 allows.

### 3. Quanome Technologies, Inc. — Token Factory Master Services Agreement, A Supplemental Agreement No. 1 And A Se

- **Section:** not identified in the stored passage
- **Agreement type:** services
- **Execution status:** appears\_executed\_unverified
- **Governing law:** State of New York
- **Public source:** [canonical page](https://www.sec.gov/Archives/edgar/data/1996192/000121390026120630/ea031102801ex10-4.htm)
- **Span ID:** `span-649421b30ef2599d8974`

**Exact source quotation**

```text
Once every twelve (12) months, on not less than thirty (30) days' prior written notice, Party A may audit Party B's controls relevant to this Agreement (including metering controls) at Party A's cost, by its own personnel or by an independent auditor acceptable to both Parties. Audits are limited so as not to access other tenants' data; on-site audits of third- party facilities are subject to the access rules of the facility operator, and Party B shall use reasonable efforts to facilitate them. Where a material non-conformity is identified, Party B shall submit a remediation plan within thirty (30) days and remediate accordingly; the cost of any re-audit arising from a material non-conformity is borne by Party B. 12.4 Security incidents. Party B shall notify Party A in writing within seventy-two (72) hours of confirming a security incident affecting Customer Content, Customer Weights or Party A's serving capacity, describing what is known, the scope of impact and the measures taken, and shall provide updates as the investigation proceeds.
```

**Why comparable:** A master services agreement recorded as governed by New York law in which the customer (Party A) may audit the provider's controls once a year, the provider must remedy what the audit finds, and the provider must give written notice of a security incident within a fixed number of hours. It bears on the audit point and on the fixed period for notice.

**Material differences:** The services are computing capacity for running AI models, and the data protected is the customer's content, not specifically personal data. The audit is at the customer's cost, limited to once a year, and needs an auditor acceptable to both parties. The seventy-two hours run from the provider confirming the incident, not from discovering it, and the notice is not also required to be prompt. Two other passages shown use shorter periods measured from discovery: one hour and twenty-four hours.

**Confidence and caveats:** medium — Execution status and governing law are machine-extracted and have not been checked against the signature page or the governing law clause. The filing is partially redacted.; The agreement is described in its title as including a supplemental agreement; which document the quoted sections belong to has not been checked.

**Issue-level orientation**

- Audit right: `mixed` — Once every twelve (12) months, on not less than thirty (30) days' prior written notice, Party A may audit Party B's controls relevant to this Agreement ... at Party A's cost, by its own personnel or by an independent auditor acceptable to both Parties Alignment: Gives the audit right the client wants, with limits a supplier would ask for: frequency, notice, cost and a say over the auditor. It is a fuller right than the fallback's annual report.
- Remedying audit findings: `favours_represented_party` — Where a material non-conformity is identified, Party B shall submit a remediation plan within thirty (30) days and remediate accordingly; the cost of any re-audit arising from a material non-conformity is borne by Party B Alignment: Not asked for in the position, but it gives the audit right consequences and is worth adding.
- Notice of a security incident within a fixed time: `mixed` — Party B shall notify Party A in writing within seventy-two (72) hours of confirming a security incident ... describing what is known, the scope of impact and the measures taken Alignment: Supplies a fixed number of hours and the content of the notice. The clock starts on confirmation, which a supplier controls, and there is no separate duty to act promptly.

## Drafting alternatives

### Preferred Position

Rewrite the section so that Supplier may use Customer Data only for the Services, must give prompt notice of a breach within a fixed number of hours, pays the costs of responding, keeps a written security program, submits to audit and returns or deletes the data at the end. Key wording: "Supplier shall use Customer Data only to provide the Services and as Customer instructs in writing. Supplier shall notify Customer in writing promptly, and in any event within \[seventy-two (72)\] hours, after becoming aware of any security breach affecting Customer Data, and shall reimburse Customer for the costs of notifying individuals and regulators, credit monitoring and remediation. Once every twelve (12) months Customer may audit Supplier's security controls. On termination or expiry Supplier shall return or delete all Customer Data."

### Moderate Fallback

Keep the purpose limitation and the return or deletion duty, but soften timing, cost and audit. Key wording: "Supplier shall notify Customer of any security breach affecting Customer Data without undue delay. Where a security breach results from Supplier's failure to comply with this Agreement, Supplier shall reimburse Customer for the reasonable costs of legally required notifications, credit monitoring and remediation. Once a year Supplier shall give Customer a report on its security controls prepared by an independent auditor, which satisfies Customer's right of audit unless the report shows a material deficiency."

### Minimal Amendment

Leave the structure and make three deletions and one addition. In 10.2, delete "and for its other business purposes, including developing and improving its products and services". In 10.3, replace "where and when notification is required by applicable law" with "promptly", and delete the second sentence. In 10.4, add: "provided that Supplier shall delete Customer Data on Customer's written request."

## Redline

Your clause marked up to the proposed revision: <del>deleted</del>, <ins>added</ins>.

10\. DATA PROTECTION

10.1 <del>Compliance.</del><ins>Compliance and Security.</ins> Supplier shall comply with the privacy laws that apply to <del>it as a provider of the Services.</del><ins>its handling of Customer Data, and shall maintain a written information security program with administrative, technical and physical safeguards designed to protect Customer Data against unauthorized access, use, disclosure or loss.</ins>

10.2 Use of Customer Data. Supplier <del>may</del><ins>shall</ins> use Customer Data, including any personal information contained in it, <ins>only</ins> to provide the Services and <del>for its other business purposes,</del><ins>as Customer instructs in writing, and shall not sell it or use it for any other purpose,</ins> including developing and improving its products and services.

10.3 Security Incidents. Supplier shall notify Customer <ins>in writing promptly, and in any event within \[seventy-two (72)\] hours, after becoming aware</ins> of a security breach affecting Customer <del>Data where and when notification is required by applicable law. Customer shall be responsible for all notifications to</del><ins>Data, describing what is known, the data affected and the measures taken. Customer shall decide whether and how</ins> individuals and regulators <del>and for all</del><ins>are notified. Supplier shall reimburse Customer for the reasonable</ins> costs arising from a security <del>breach.</del><ins>breach, including the costs of notifying individuals and regulators, a call center, credit monitoring for affected individuals and remediation.</ins>

<del>10.4 Retention. Supplier may retain Customer Data after termination or expiry of this Agreement in accordance with its standard retention practices.</del><ins>10.4 Return and Deletion. On termination or expiry of this Agreement, Supplier shall, at Customer's election, return or delete all Customer Data within \[thirty (30)\] days and confirm in writing that it has done so, except to the extent applicable law requires Supplier to retain it.</ins>

<ins>10.5 Audit. Once every twelve (12) months, and after any security breach affecting Customer Data, Customer may audit Supplier's security controls relevant to Customer Data, on not less than \[thirty (30)\] days' written notice, by its own personnel or by an independent auditor. Supplier shall remedy any material non-conformity the audit identifies within \[thirty (30)\] days.</ins>

## Proposed revision (clean)

```text
10. DATA PROTECTION

10.1 Compliance and Security. Supplier shall comply with the privacy laws that apply to its handling of Customer Data, and shall maintain a written information security program with administrative, technical and physical safeguards designed to protect Customer Data against unauthorized access, use, disclosure or loss.

10.2 Use of Customer Data. Supplier shall use Customer Data, including any personal information contained in it, only to provide the Services and as Customer instructs in writing, and shall not sell it or use it for any other purpose, including developing and improving its products and services.

10.3 Security Incidents. Supplier shall notify Customer in writing promptly, and in any event within [seventy-two (72)] hours, after becoming aware of a security breach affecting Customer Data, describing what is known, the data affected and the measures taken. Customer shall decide whether and how individuals and regulators are notified. Supplier shall reimburse Customer for the reasonable costs arising from a security breach, including the costs of notifying individuals and regulators, a call center, credit monitoring for affected individuals and remediation.

10.4 Return and Deletion. On termination or expiry of this Agreement, Supplier shall, at Customer's election, return or delete all Customer Data within [thirty (30)] days and confirm in writing that it has done so, except to the extent applicable law requires Supplier to retain it.

10.5 Audit. Once every twelve (12) months, and after any security breach affecting Customer Data, Customer may audit Supplier's security controls relevant to Customer Data, on not less than [thirty (30)] days' written notice, by its own personnel or by an independent auditor. Supplier shall remedy any material non-conformity the audit identifies within [thirty (30)] days.
```

## Drafting rationale

The revision keeps the four sub-clauses, reverses what each does and adds a fifth for audit. 10.1 adds the written security program the client asked for. 10.2 confines use to the Services and Customer's instructions, as the second precedent does, and names the product development use it removes. 10.3 sets a fixed period for notice, gives Customer the decision on notifications and makes Supplier reimburse the costs, following the first precedent's structure and using a shorter version of its list; the seventy-two hours is the figure in the third precedent but runs from awareness, not confirmation. 10.4 replaces the right to retain with a duty to return or delete. 10.5 follows the third precedent's annual audit and its duty to remedy what the audit finds.

## Negotiation notes

Expect Supplier to object most to open-ended breach costs and to ask that they be limited to breaches it caused, limited to legally required notifications, or brought under the liability cap. The fallback concedes the first of these. One other passage shown expressly puts remediation actions under that agreement's damages cap, so check where these costs sit against the limitation of liability clause, which was not supplied. On timing, the passages shown range from one hour to seventy-two hours and differ on whether the clock starts at discovery or confirmation; the starting point matters as much as the number. On audit, Supplier is likely to offer an independent report in place of an inspection, which is the fallback. On 10.2, Supplier may ask to keep using data in aggregated or de-identified form; the instructions do not cover that and the client should decide.

The same comparison is in `redline.diff` for use with software.

## Human-review flags

- Written information security program: I did not select a passage for this point. The second precedent's passage refers to minimum technical and organisational measures in an exhibit, and one other passage shown (execution status unknown, recorded as Nevada law) requires "a documented written information security program".
- Return or deletion at the end of the agreement: no passage selected supports this, and I did not find clear support for it in the passages I read closely.
- Fallback, costs limited to Supplier's failure to comply: the first precedent's passage does not show whether reimbursement depends on the provider's fault. Fallback, annual independent report: no passage selected provides for a report in place of an audit.
- Privacy and breach notification statutes may set their own duties and time limits for Customer and for Supplier. Which statutes apply to this Customer Data has not been considered here.
- The limitation of liability clause of this Agreement was not supplied. Whether breach costs fall inside or outside any cap is not addressed by the revision.
- All three precedents are recorded as governed by New York law and as appearing executed; none has been checked against its governing law clause or signature page, and all three filings are partially redacted.
- The figures in square brackets (hours for notice, days for return or deletion, audit notice and remediation periods) are placeholders for the lawyer to settle.

## Limitations (as stated by the model)

This compares the clause with a small set of retrieved passages and offers generated drafting against the confirmed instructions. It is not legal advice, has not been reviewed by a lawyer, and says nothing about how often terms like these are agreed.
