# Initialize and publish the repository

These commands are instructions only. Nothing has been published externally.

## Final local review

From the `dealbrief` directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m unittest discover -s tests -v
clausemap build
clausemap finalize --prepared demo/prepared-matter.json \
  --analysis demo/model-analysis.json --output-dir demo/output
```

Review `CLAIMS.md`, `docs/archive/COLLECTION_REPORT.md`, `docs/LIMITATIONS.md`, the full
`demo/output/`, and the rights decisions in `docs/archive/PM_REVIEW_SPEC.md`. Confirm that no
client material, credentials, personal contact information, local corpus text,
canonical spans, SQLite database, or run output is staged.

## Initialize Git

```bash
git init
git branch -M main
git add .
git status --short
git diff --cached --stat
git commit -m "Initial ClauseMap V1"
```

If Git has no author identity configured, set the name and email you want displayed on
public commits before committing. Do not add an email address to project source files.

## Publish with GitHub CLI

After reviewing the staged commit and explicitly deciding to publish:

```bash
gh auth status
gh repo create clausemap --public --source . --remote origin --push
```

Alternatively create an empty GitHub repository in the browser, then:

```bash
git remote add origin https://github.com/YOUR-USER/clausemap.git
git push -u origin main
```

Do not run either publication path until the owner approves public release and the
quotation/redistribution position.
