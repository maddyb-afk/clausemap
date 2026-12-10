# ClauseMap workflow commands

Run commands from the repository root after installing dependencies and building the
local index.

## One-command route

When a model backend is configured (or the user will carry the prompt to a model
themselves), the whole workflow below runs as one command, with the same
verification:

```bash
clausemap run --file AGREEMENT.docx --category CATEGORY_ID \
  --agreement-type CONFIRMED_TYPE --represented-party CONFIRMED_PARTY \
  --commercial-role CONFIRMED_ROLE --governing-law CONFIRMED_OR_UNKNOWN \
  --preferred-outcome CONFIRMED_POSITION --acceptable-fallback CONFIRMED_FALLBACK \
  --precedent-policy executed_only --output-dir runs/MATTER_ID
```

Add `--backend manual` to write `prompt.txt` instead of calling a model, then repeat
with `--model-reply REPLY_FILE`. `clausemap serve` offers the same steps in a local
web page. The step-by-step commands that follow remain available and are what the
one-command route runs internally.

## Prepare confidential input

For a file:

```bash
clausemap prepare --file AGREEMENT.docx --category CATEGORY_ID \
  --agreement-type CONFIRMED_TYPE --represented-party CONFIRMED_PARTY \
  --commercial-role CONFIRMED_ROLE --governing-law CONFIRMED_OR_UNKNOWN \
  --preferred-outcome CONFIRMED_POSITION --acceptable-fallback CONFIRMED_FALLBACK \
  --precedent-policy executed_only --output runs/MATTER_ID/prepared-matter.json
```

For pasted text, send the content through standard input with `--stdin`; do not put
confidential text in a shell argument. The command processes pasted content in memory.
Save the structured output only in a user-approved local run directory, which is
Git-ignored by default.

If `confirmation_required` is non-empty, pause and obtain those answers. If multiple
`selected_clause_candidates` are returned, show concise section references and ask
which is in scope.

## Retrieve precedents

```bash
clausemap search --category CATEGORY_ID --query "plain search terms" --limit 10
clausemap evidence SPAN_ID --neighbors 1
```

Apply filters only when they reflect confirmed intake or audited corpus metadata.
Create an eligible comparator set before text search using formation/document class,
agreement type, parties and roles, industry, transaction model, bargaining context,
governing law, execution status, and provenance. Standard clickwrap terms are eligible
only for a clickwrap input; user permission alone cannot override that gate. Search results marked
`machine_candidate_unvalidated` require review and are not legal classifications.

## Prepare model analysis

Write a local JSON file conforming to `schemas/model-analysis.schema.json`. For each
precedent, identify `span_id`, `quote_start`, and `quote_end` relative to that stored
span. The model supplies analysis and generated drafting but does not supply a quoted
string. Every drafting option lists the precedent span IDs that informed it.

## Verify and export

```bash
clausemap finalize --prepared PREPARED.json --analysis ANALYSIS.json \
  --output-dir runs/MATTER_ID
```

The finalizer produces `recommendation.md`, `recommendation.json`, `sources.json`,
`review_log.json`, and, when adaptation is present, `redline.diff`. A failure is a hard
stop; do not manually bypass quote or span validation.
