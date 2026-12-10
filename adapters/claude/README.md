# Claude adapter

Claude uses a copied installation of the same canonical `skills/clausemap/` directory.
There is no separate Claude legal prompt, taxonomy, or schema.

Install it for this checkout:

```bash
python scripts/install_skill.py claude --scope project
```

Then invoke the installed `clausemap` skill according to the Claude environment's
current skill-discovery procedure and run the common fixture manually. This adapter is
provided for compatibility review; runtime parity is not claimed until that procedure
has actually been completed and recorded.
