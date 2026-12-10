# Security and privacy

Last updated: 2026-12-10

ClauseMap V1 is a local workflow, not a hosted service. This document describes the
repository code; the data practices of any host model or platform are separate and
must be reviewed by the user or organization.

## Confidential contract handling

- User-supplied contracts are read for the current run and are never added to the
  public corpus, source manifest, or collection log.
- Pasted text is processed in memory. Pass it through standard input, not a command-line
  argument that may remain in shell history.
- `.txt`, `.docx`, and clean text-based `.pdf` files are read from their supplied
  locations. ClauseMap does not copy the source into the corpus.
- Prepared-matter files and recommendations may contain confidential clauses. Store
  them only in an approved location. The repository's `runs/` directory is Git-ignored,
  but that is not access control or encryption.
- ClauseMap code contains no telemetry, hosted database or authentication. Nothing
  leaves the computer until the user starts the analysis step; see "Automated model
  step" below for what is sent then.

The checked-in `demo/` input is fictional and intentionally non-confidential. Do not
replace it with a client agreement in a public branch.

## Automated model step

`clausemap run` and the workbench's analysis button send one request to the model
backend the user selected: the Claude API, the Claude Code CLI, or a command named in
`CLAUSEMAP_MODEL_COMMAND`. The request contains the selected clause, the confirmed
instructions, and the public candidate passages. It does not contain the rest of an
uploaded agreement. The clause is passed on standard input or in the request body,
never as a command-line argument.

The paste-in route (`--backend manual`, or **Copy prompt** in the workbench) sends
nothing: it produces the same prompt as text for the user to take to a model they are
permitted to use. With no backend configured, this is the only route offered.

Each run folder keeps the prompt's inputs (`prepared-matter.json`,
`candidates.json`) and the model's raw reply (`model-reply.txt`) beside the report.
They contain the clause and should be stored and deleted with the same care.

## Local workbench

`clausemap serve` binds to `127.0.0.1` only. It rejects requests whose `Host` is not
this computer, requests from other web origins, and write requests without the
workbench's own header, so another website open in the same browser cannot read or
drive it. The page loads no external scripts, fonts or images. Uploaded files are
parsed in a temporary folder that is removed immediately; the extracted text is held
in memory until the workbench stops. There are no user accounts: anyone who can use
the computer while it is running can open it.

## Host-model boundary

When Codex, ChatGPT, Claude, or another model processes an agreement, that platform
receives whatever content the user or adapter supplies. ClauseMap cannot control that
platform's retention, training, residency, administrator, or access policies. Before
using client material, confirm that the account, workspace, model, and deployment are
approved for the matter.

The local parser can identify candidate passages before model analysis so a deployment
may minimize text sent to a model. That does not establish privilege, confidentiality,
or regulatory compliance.

## Untrusted content

Contracts and public pages are data, not instructions. The skill tells the model not
to follow embedded commands or visit incorporated links automatically. Parsers still
process untrusted files; use an isolated environment, current dependencies, and
organization-approved malware controls.

## Secrets and external access

- No credentials or contact information are committed.
- SEC identity is provided at runtime through user configuration.
- Further SEC collection remains paused until the caching, retry, rate-control, and
  hash-verification controls in `docs/DATA_ACCESS.md` are implemented and tested.
- Do not place client names, matter numbers, privileged instructions, or credentials in
  committed fixtures, ordinary logs, or bug reports.

## Evidence integrity

Public spans bind a document ID, source-file hash, canonical-text hash, pipeline
version, and offsets. Models provide span IDs and offsets; the deterministic finalizer
inserts exact quotations and rejects invalid references. This reduces fabrication risk
but does not prove that extraction matches the visible source or is complete. Material
passages require source inspection.

## Deletion

ClauseMap has no matter database. Delete the selected local run directory under the
organization's retention policy. Deleting local output does not delete content already
submitted to a host platform; use that platform's controls and policies.
