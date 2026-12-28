# Demo: termination (customer-side services agreement)

A master services agreement that the supplier can leave at will and the customer can barely
leave at all. To click through it, open
[`example/termination.html`](../../example/termination.html) in a browser.

## The matter

- **Input** (`sample-agreement.txt`): an original, indicative Section 14 written for this
  demo; it is not a real client's document. The supplier may terminate at any time on thirty
  days' notice. The customer may terminate only for a material breach left unremedied for
  ninety days. All fees for the rest of the term fall due on any termination and nothing is
  refunded. The supplier owes no help after termination.
- **Represented party:** Customer. **Governing law:** Delaware.
- **Preferred outcome:** termination for convenience by the customer; termination by either
  party for material breach not cured within thirty days, and on insolvency; transition
  assistance; a refund of prepaid fees for the period after termination.
- **Fallback:** convenience only after an initial period, with fees through the notice
  period; transition assistance at the supplier's then-current rates.

## What the model chose

The search showed the model 24 passages. It chose three, all from agreements filed with the
US Securities and Exchange Commission (SEC):

| Precedent | What it contributes |
|---|---|
| Brag House Holdings, Inc., software-as-a-service agreement, §12(c) (Delaware) | The customer alone may terminate on sixty days' notice, and the provider must help move its data and wind down at no extra cost. |
| Ellie Mae Inc, master services agreement with Savvis (New York) | Termination for breach not cured within thirty days, with a refund of prepaid fees for services not rendered, and termination on the provider's insolvency without early termination charges. |
| Pelthos Therapeutics Inc., master services agreement, §12.5.1 (Delaware) | On any termination the supplier must help transfer the services to the customer or a third party, for a further reasonable cost. |

The report also says what the passages do **not** support: no passage chosen refunds prepaid
fees on a termination for convenience, and none charges transition assistance at
then-current rates. It flags that the instructions say nothing about the supplier's own
right to terminate at will, which the revision leaves in place.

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
- It read the opening of each of the 24 passages (about 1,500 characters) and five in full.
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
D=demo/termination
clausemap finalize --prepared $D/prepared-matter.json \
  --analysis $D/model-analysis.json --output-dir $D/output
```

This rebuilds the report from the stored agreements and should change nothing. Passage IDs
depend on the corpus build; if the source text or the text-preparation rules change, the
saved files should be updated openly, not bypassed.
