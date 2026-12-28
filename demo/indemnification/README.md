# Demo: indemnification (licensee-side software license)

A software license whose indemnity clause runs entirely the licensor's way. To click through
it, open [`example/indemnification.html`](../../example/indemnification.html) in a browser.

## The matter

- **Input** (`sample-agreement.txt`): an original, indicative Section 10 written for this
  demo; it is not a real client's document. The licensee indemnifies the licensor for
  anything arising from its use of the software. The licensor gives no infringement
  indemnity and may simply terminate. The licensor controls every claim and may settle on
  terms that bind the licensee.
- **Represented party:** Licensee. **Governing law:** California.
- **Preferred outcome:** a licensor indemnity for third-party infringement claims; a duty to
  procure the right to continue, replace or modify the software, or refund the fees; no
  settlement that binds the licensee without its consent; prompt notice and a right to take
  part in the defense; the licensee's own indemnity limited to its breach of the license.
- **Fallback:** an infringement indemnity limited to patents, copyrights and trade secrets,
  with exclusions for the licensee's modifications and combinations.

## What the model chose

The search showed the model 24 passages. It chose three, all from agreements filed with the
US Securities and Exchange Commission (SEC):

| Precedent | What it contributes |
|---|---|
| GlobeTrac Inc, technology license agreement, Article 15 (Florida) | No settlement that admits the licensee's liability or imposes obligations on it without its written consent; a duty to procure, replace or modify, or refund all fees, once the asset is held to infringe. |
| CrowdGather, Inc., software license agreement, §6.2 (governing law not recorded) | The infringement indemnity itself, the licensee's right to take part with its own counsel, and a duty to procure or replace that is additional to the indemnity. |
| Pareteum Corp, software license agreement, §9(b) (California) | A licensee indemnity confined to a list of events the licensee causes. The list is wider than breach of the license alone. |

The report also says what the passages do **not** support: none of the three uses an
injunction as the trigger, and none limits the licensee's indemnity to breach alone.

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
- It read 14 of the 24 passages in full and the opening of the other ten.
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
D=demo/indemnification
clausemap finalize --prepared $D/prepared-matter.json \
  --analysis $D/model-analysis.json --output-dir $D/output
```

This rebuilds the report from the stored agreements and should change nothing. Passage IDs
depend on the corpus build; if the source text or the text-preparation rules change, the
saved files should be updated openly, not bypassed.
