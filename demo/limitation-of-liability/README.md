# Showcase demo: limitation of liability (customer-side technology MSA)

This demo shows ClauseMap on the clause that customers of technology services most often
have to fix: a supplier-favourable limitation of liability in a master services agreement (MSA).
It is a real run: the search, one live model reply and the automatic checks, on 2026-12-11.

## The matter

- **Input** (`sample-agreement.txt`): an original, fictional Section 12 written for this demo.
  Supplier's liability is capped at three months' fees with no floor. Loss of data and data
  restoration costs are excluded. Section 12.3 pulls confidentiality, data protection and
  indemnity claims inside the cap, and there is no carve-out for gross negligence or wilful
  misconduct.
- **Represented party:** Customer.
- **Preferred outcome:** a cap of at least 12 months' fees with a fixed floor; uncapped (or
  super-capped) carve-outs for confidentiality and data protection breach, IP indemnity, and gross
  negligence or wilful misconduct; data restoration costs recoverable as direct loss.
- **Fallback:** a 2–3x super-cap for data protection and confidentiality breaches.

## What the model chose

The search showed the model 12 passages. It chose three, all from agreements filed with the US
Securities and Exchange Commission (SEC):

| Precedent | What it contributes |
|---|---|
| Inspirato Inc, master services agreement, §17.3 (New York) | A tiered structure: a general cap, a separate US$10 million super-cap for confidentiality and compliance-with-laws breaches, and fraud and gross negligence uncapped. Its general cap has a ceiling, not the floor the Customer wants. |
| ArcherDX, Inc., master services agreement, §12.1 (Sweden) | A list of liabilities that nothing in the agreement limits: wilful misconduct, gross negligence, breach of confidentiality and data protection obligations, and indemnities. All of it is mutual. |
| Kodiak AI, Inc., master services agreement, §24 (New York) | A "greater of" cap, the mechanism for a fixed floor. Both limbs are redacted, so it supports the structure and no figure. |

The report also says plainly what the corpus does **not** support. No passage the model was
shown treats data restoration costs as direct loss, shows a fixed floor with a visible figure,
or names an IP indemnity, so those parts of the proposed clause rest on the lawyer's own judgment.

## Files

- `prepared-matter.json`: the clause and the confirmed position, as the run recorded them.
- `model-reply.txt`: the model's reply, unedited. The model copies the words it relies on; it
  does not supply the quotations in the report.
- `model-analysis.json`: the same reply after the checks, with each quotation reduced to a
  passage ID and character offsets.
- [`output/recommendation.md`](output/recommendation.md): the full report, with exact quotations,
  issue-level orientation, three drafting alternatives, a proposed Section 12 and negotiation notes.
- [`output/redline.diff`](output/redline.diff): a mechanical comparison of current and proposed text.
- `output/sources.json` and `output/review_log.json`: provenance and verification record.

## What is and is not original to the run

- The model was Claude, called through the workbench's Analyse button (the Claude Code
  command-line backend). Its first reply was refused by the checks and was not kept; the second
  was accepted, and all three of its quotations matched the stored text exactly.
- The search ran on the corpus as it stood that day, which was a third of today's size. On
  today's corpus the same search ranks two of the three passages 6th and 7th, and the third 23rd.
- The report here was produced from the saved analysis by this version's code. Compared with
  what was on screen that night, each quotation is shown as whole sentences (the first now
  begins at its "17.3" paragraph number), and headings name the filing company.
- Labels were corrected after the run. The model's notes describe ArcherDX as "of unknown
  execution status"; the label line above its quotation now says it appears executed, because
  signature blocks are now read. The model's words were left as it wrote them.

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

To inspect a precedent's full stored text: `clausemap evidence span-a87e4a94b546a628b735 --neighbors 1`.

Passage IDs depend on the corpus build. If source text or the text-preparation rules change,
the IDs may change and the saved files should be updated openly, not bypassed.
