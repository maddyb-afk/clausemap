# Showcase demo: limitation of liability (customer-side technology MSA)

This demo shows ClauseMap on the clause that customers of technology services most often
have to fix: a supplier-favourable limitation of liability in a master services agreement (MSA).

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

## What ClauseMap retrieved

Three agreements filed with the US Securities and Exchange Commission (SEC), selected from
limitation-of-liability candidates in the local corpus after reading each span in full:

| Precedent | What it contributes |
|---|---|
| AGEYE / YQAI software licence, §10 (Delaware) | The exact cap the Customer wants: greater of 12 months' fees or US$100,000, with carve-outs for indemnities, confidentiality and wilful misconduct. It also shows a trap: §10.3 re-caps IP-infringement liability. |
| Swirlds software licence (Coro Global filing), §9.3 (Texas) | Carve-outs that disapply both the cap and the consequential-loss exclusion, including gross negligence. |
| LeddarTech software licence, §10 (New York) | A defined "Excluded Liabilities" term used once for both the cap and the exclusion. |

The report also says plainly what the corpus does **not** support. None of the three precedents
carves data protection out of the cap or treats data restoration as direct loss, so those
asks rest on the lawyer's own judgment.

## Outputs

- [`output/recommendation.md`](output/recommendation.md): the full report, with exact quotations,
  issue-level orientation, three drafting alternatives, a proposed Section 12 and negotiation notes.
- [`output/redline.diff`](output/redline.diff): a mechanical comparison of current and proposed text.
- `output/sources.json` and `output/review_log.json`: provenance and verification record.

Every quotation in the report was inserted by the finalizer from stored span offsets, not
typed by the model. If the model had cited a span or offset that does not exist, finalization would have failed.

## Status of the analysis

`model-analysis.json` is the model step: a machine-drafted analysis written to the
`schemas/model-analysis.schema.json` contract. **It has not been validated by the author or
any other lawyer.** It is a demonstration of the workflow, not legal advice, an enforceability
opinion, or evidence of market practice. The floor amounts in brackets are placeholders.

## Reproduce

From the repository root, after `pip install -e ".[dev]"` and `clausemap build`:

```bash
D=demo/limitation-of-liability

clausemap prepare --file $D/sample-agreement.txt --category limitation_of_liability \
  --agreement-type services_agreement --represented-party Customer \
  --commercial-role customer --governing-law unknown \
  --preferred-outcome "cap of at least 12 months' fees with a fixed monetary floor; uncapped or super-capped carve-outs for confidentiality and data protection breach, IP indemnity, and gross negligence or wilful misconduct; data restoration costs recoverable as direct loss" \
  --acceptable-fallback "a separate super-cap of 2-3x annual fees for data protection and confidentiality breaches, with gross negligence, wilful misconduct and IP indemnity uncapped" \
  --precedent-policy executed_and_standard_terms \
  --output $D/prepared-matter.json

clausemap finalize --prepared $D/prepared-matter.json \
  --analysis $D/model-analysis.json --output-dir $D/output
```

To inspect a precedent's full stored text: `clausemap evidence span-adb83b776560df4e376e --neighbors 1`.

Span IDs depend on the corpus build. If source text or the canonicalization pipeline changes,
the IDs may change and the fixture should be updated transparently, not bypassed.
