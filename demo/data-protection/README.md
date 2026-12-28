# Demo: data protection (customer-side services agreement)

A master services agreement whose data protection clause lets the supplier use the customer's
data as it likes and leaves the customer with the cost of any breach. To click through it,
open [`example/data-protection.html`](../../example/data-protection.html) in a browser.

## The matter

- **Input** (`sample-agreement.txt`): an original, indicative Section 10 written for this
  demo; it is not a real client's document. The supplier may use customer data for its own
  business purposes, gives notice of a breach only where the law requires it, leaves every
  notification and cost to the customer, and may keep the data after the agreement ends.
- **Represented party:** Customer. **Governing law:** New York.
- **Preferred outcome:** prompt notice of a security breach within a fixed number of hours;
  the supplier pays for notifying individuals, credit monitoring and remediation; a written
  information security program; a right to audit; use of customer data only for the
  services, with return or deletion at the end.
- **Fallback:** notice without undue delay; breach costs only where the supplier failed to
  comply; an annual independent security report in place of an audit.

## What the model chose

The search showed the model 24 passages. It chose three, all from agreements filed with the
US Securities and Exchange Commission (SEC) and recorded as governed by New York law:

| Precedent | What it contributes |
|---|---|
| iShares Bitcoin Premium Income ETF, master services agreement, §13.2 | The provider reimburses the customer's costs of responding to a breach: notifications, a call centre, legal fees and credit reporting services. |
| SOAR AI, Inc., master services agreement, §5(a) | Personal data may be processed only to provide the services or on the customer's written instructions, and may not be sold or combined with other data. |
| Quanome Technologies, Inc., master services agreement, §12.3 to §12.4 | An annual audit right with a duty to remedy what it finds, and written notice of a security incident within seventy-two hours. |

The report also says what the passages do **not** support: the model chose no passage for a
written information security program or for return or deletion at the end of the agreement,
and none shows whether breach costs depend on the supplier's fault.

## Files

- `sample-agreement.txt`: the clause.
- `prepared-matter.json`: the clause and the confirmed position, as the run recorded them.
- `model-reply.txt`: the model's reply as ClauseMap received it.
- `model-analysis.json`: the same reply after the checks, with each quotation reduced to a
  passage ID and character offsets.
- [`output/recommendation.md`](output/recommendation.md): the full report, with exact
  quotations, issue-level orientation, three drafting alternatives, the clause redlined and
  clean, and negotiation notes.
- `output/redline.diff`, `output/sources.json` and `output/review_log.json`: the comparison
  for use with software, provenance, and the verification record.

## How this run was made

- A run of 2026-12-29 on the public corpus of 2,868 SEC agreements. The model was Claude
  Fable 5.2, through the paste-in route: ClauseMap wrote the prompt, and the reply was given
  back to it with `--model-reply`. All three quotations matched the stored text exactly on
  the first reply.
- It read the opening of each of the 24 passages (about 1,300 characters) and three in full, with parts of a fourth.
- The assistant did not type its quotations. It named where each one starts and ends and a
  short script copied the words from the passage it had been shown. ClauseMap then checked
  each against the stored agreement, as it does for any reply.
- It is not an independent test. The same assistant wrote the clause and the instructions.

## Status of the analysis

**The analysis has not been validated by the author or any other lawyer.** It is a
demonstration of the workflow, not legal advice, an enforceability opinion, or evidence of
market practice. Anything in square brackets in the proposed clause is a placeholder.

## Reproduce

From the repository root, after `pip install -e ".[dev]"` and `clausemap build`:

```bash
D=demo/data-protection
clausemap finalize --prepared $D/prepared-matter.json \
  --analysis $D/model-analysis.json --output-dir $D/output
```

This rebuilds the report from the stored agreements and should change nothing. Passage IDs
depend on the corpus build; if the source text or the text-preparation rules change, the
saved files should be updated openly, not bypassed.
