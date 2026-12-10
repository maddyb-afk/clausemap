# Codex adapter

ClauseMap's Codex adapter is the canonical `skills/clausemap/` Agent Skill. It invokes
the repository CLI and schemas; it contains no separate legal taxonomy or playbook.

Install it for this checkout:

```bash
python scripts/install_skill.py codex --scope project
```

Codex discovers repository skills under `.agents/skills`. Invoke ClauseMap explicitly
with `$clausemap`, or describe a matching precedent-retrieval task. Run the documented
demo before claiming the adapter works in a particular Codex environment.
