# Showcase demo: limitation of liability (customer-side technology MSA)

This demo shows ClauseMap on the clause that customers of technology services most often
have to fix: a supplier-favourable limitation of liability in a master services agreement (MSA).
It is a saved run of 2026-12-27: the search, one model reply and the automatic checks.
To click through it, open [`example/index.html`](../../example/index.html) in a browser.

## The matter

- **Input** (`sample-agreement.txt`): an original, indicative Section 12 written for this demo; it is not a real client's document.
  Supplier's liability is capped at three months' fees with no floor. Loss of data and data
  restoration costs are excluded. Section 12.3 pulls confidentiality, data protection and
  indemnity claims inside the cap, and there is no carve-out for gross negligence or wilful
  misconduct.
- **Represented party:** Customer. **Governing law:** New York.
- **Preferred outcome:** a cap of at least 12 months' fees with a fixed floor; uncapped (or
  super-capped) carve-outs for confidentiality and data protection breach, IP indemnity, and gross
  negligence or wilful misconduct; data restoration costs recoverable as direct loss.
- **Fallback:** a 2–3x super-cap for data protection and confidentiality breaches.

## What the model chose

The search showed the model 24 passages. It chose three, all from agreements filed with the US
Securities and Exchange Commission (SEC):

| Precedent | What it contributes |
|---|---|
| SEALSQ Corp, master purchase agreement, §22.2 (New York) | A cap at the greater of US$5,000,000 and twelve months' payments, with confidentiality, third-party IP and most supplier indemnities outside it. It is a goods agreement, with Cisco as the buyer. |
| SOAR AI, Inc., master services agreement, §9 (New York) | One list that takes confidentiality, the provider's data obligations, data incidents, indemnities, and gross negligence or willful misconduct outside the limits. |
| Levi Strauss & Co, master services agreement, §27.2 (California) | The reasonable costs of reconstructing or reloading data are agreed to be direct damages. |

The report also says what the passages shown do **not** support: none sets a separate cap as high
as the fallback's 2–3x annual fees. The nearest, in an AssetMark agreement under New York law, is
eighteen months' charges.

## Files

- `prepared-matter.json`: the clause and the confirmed position, as the run recorded them.
- `model-reply.txt`: the model's reply, unedited. The model copies the words it relies on; it
  does not supply the quotations in the report.
- `model-analysis.json`: the same reply after the checks, with each quotation reduced to a
  passage ID and character offsets.
- [`output/recommendation.md`](output/recommendation.md): the full report, with exact quotations,
  issue-level orientation, three drafting alternatives, Section 12 redlined and clean, and
  negotiation notes.
- [`output/redline.diff`](output/redline.diff): the same comparison, for use with software.
- `output/sources.json` and `output/review_log.json`: provenance and verification record.

## How this run was made

- The model was Claude Opus 5.6, through the paste-in route: ClauseMap wrote the prompt, and the
  reply was given back to it with `--model-reply`. All three quotations
  matched the stored text exactly.
- It is not an independent test. The same AI assistant built this version of the search and
  already knew that the library held passages on data restoration.
- The earlier run of 2026-12-11 (v5, 12 passages, a smaller library) found no passage treating data
  restoration as direct loss and no visible figure for a floor. It is in the repository's history.

## Status of the analysis

**The analysis has not been validated by the author or any other lawyer.** It is a
demonstration of the workflow, not legal advice, an enforceability opinion, or evidence of
market practice. The amounts in brackets in the proposed clause are placeholders.

## Reproduce

From the repository root, after `pip install -e ".[dev]"` and `clausemap build`:

```bash
D=demo/limitation-of-liability
clausemap finalize --prepared $D/prepared-matter.json \
  --analysis $D/model-analysis.json --output-dir $D/output
```

This rebuilds the report from the stored agreements and should change nothing. To run the
matter afresh with a model of your own, use the `clausemap run` command in the main README;
a new reply will not be word for word the same.

To inspect a precedent's full stored text: `clausemap evidence span-433a0ef03daa1cad6cf2 --neighbors 1`.

Passage IDs depend on the corpus build. If source text or the text-preparation rules change,
the IDs may change and the saved files should be updated openly, not bypassed.
