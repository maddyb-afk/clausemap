# ClauseMap demonstration

> **Needs the online terms first.** This demo's precedents are published online terms,
> which are not kept in the repository (see `corpus/README.md`). Fetch them with
> `python scripts/collect.py --source-kind canonical_web` and rebuild the index; until
> then `finalize` stops with "Unknown precedent span". The
> [limitation-of-liability demo](limitation-of-liability/README.md) runs from a fresh
> copy as it is.

This demonstration uses a project-authored, non-confidential sample clause and three
public standard online terms. The indicative customer position permits affiliate and
successor assignment. Standard terms are expressly allowed for the demo.

Assignment is an arbitrary demonstration category, not a ClauseMap product priority.
The analysis and playbook are machine-drafted and unvalidated. The demo is not a
benchmark, market survey, enforceability opinion, or statement that the sources are
negotiated agreements.

After installing dependencies and rebuilding the local corpus index, reproduce the
input preparation with:

```bash
clausemap prepare --file demo/sample-agreement.txt --category assignment \
  --agreement-type services_agreement --represented-party Customer \
  --commercial-role customer --governing-law unknown \
  --preferred-outcome "permit assignment to affiliates and transaction successors without consent" \
  --acceptable-fallback "consent not unreasonably withheld, conditioned, or delayed" \
  --precedent-policy executed_and_standard_terms \
  --output demo/prepared-matter.json
```

The checked-in `model-analysis.json` records the provisional model step. Finalize it:

```bash
clausemap finalize --prepared demo/prepared-matter.json \
  --analysis demo/model-analysis.json --output-dir demo/output
```

The finalizer retrieves source text from the local index, inserts exact quotations,
checks offsets, and creates the report and audit files. If a live source changes, the
stored document hash and span ID may change; update the fixture transparently rather
than bypassing validation.
