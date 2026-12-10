# Platform access to the ClauseMap core

Status: design checkpoint; adapters not yet claimed as tested  
Last updated: 2026-09-20

## Shared core

ClauseMap's deterministic evidence core is a local command-line program. It builds and
queries the same SQLite index and emits the same versioned JSON regardless of which
host model later consumes the evidence. Its principal commands are `build`, `search`,
`span`, `evidence`, `verify-quote`, and `diff`.

The host model must not reproduce a quotation from memory. It requests a source span or
evidence package, selects an exact substring, and submits that substring to
`verify-quote`. Model-mediated outputs cite the relied-upon span IDs.

OpenAI's current [Build skills documentation](https://learn.chatgpt.com/docs/build-skills)
describes a skill as a `SKILL.md` directory with optional scripts and references, and
documents availability in ChatGPT desktop and Codex. ClauseMap follows that structure.

## Codex

A repository skill can instruct Codex to invoke the local CLI, validate returned JSON,
perform the model-mediated analysis, and write outputs only to the designated run
directory. Codex has a workspace and terminal surface, so the first adapter will be a
thin skill plus command examples. This path has not yet passed the complete demo.

## ChatGPT

ChatGPT is a separate technical surface from Codex. A `SKILL.md` file alone does not
establish that an ordinary ChatGPT conversation can run an arbitrary local CLI.
ChatGPT access therefore requires an environment that supports the skill and exposes
the repository tools, or a later justified remote interface. V1 will document manual
use if that execution surface is unavailable; it will not claim working ChatGPT parity.

## Claude

The canonical skill and schemas may be packaged in a Claude-compatible skill folder.
The Claude adapter must invoke the same CLI and may not duplicate taxonomy or legal
workflow logic. If Claude cannot be run in the development environment, ClauseMap will
provide an adapter and manual fixture procedure while marking runtime parity untested.

## Why V1 uses a CLI

A CLI is the smallest interface that keeps evidence operations inspectable and locally
reproducible. An MCP server, hosted API, or web application would add operational and
security scope that the current workflow does not require. Such an interface should be
added only when a supported platform cannot access the CLI or evaluation demonstrates
a concrete need.
