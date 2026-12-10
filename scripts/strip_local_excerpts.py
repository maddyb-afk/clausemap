#!/usr/bin/env python3
"""Remove the words of local-only sources from the review sheet of one version.

Run by scripts/make_public_copy.sh inside `git filter-branch --index-filter`, so it
works on the index of the commit being rewritten. Passages in the lawyer review sheet
that come from a source other than an SEC filing (published online terms) keep their
row, source URL and labels, but their text is replaced by a note. Those texts are not
published; see "Reuse terms by source" in docs/DATA_ACCESS.md.
"""

import csv
import io
import subprocess

PATHS = ["eval/review/review_sheet.csv"]
NOTE = "[Passage from published online terms; its text is kept out of the public repository. See the source URL.]"


def git(*args, data=None):
    return subprocess.run(["git", *args], input=data, capture_output=True, check=True).stdout


def strip(text: str) -> str:
    """The sheet with the text of every non-SEC passage replaced by NOTE."""
    newline = "\r\n" if "\r\n" in text else "\n"
    rows = list(csv.reader(io.StringIO(text, newline="")))
    if not rows or "candidate_text" not in rows[0] or "source_url" not in rows[0]:
        return text
    text_column, url_column = rows[0].index("candidate_text"), rows[0].index("source_url")
    for row in rows[1:]:
        if len(row) > max(text_column, url_column) and row[text_column] and "sec.gov" not in row[url_column]:
            row[text_column] = NOTE
    output = io.StringIO(newline="")
    csv.writer(output, lineterminator=newline).writerows(rows)
    return output.getvalue()


def main() -> int:
    for path in PATHS:
        listed = git("ls-files", "-s", "--", path).decode().split()
        if not listed:
            continue
        original = git("show", f":{path}").decode("utf-8")
        cleaned = strip(original)
        if cleaned != original:
            blob = git("hash-object", "-w", "--stdin", data=cleaned.encode("utf-8")).decode().strip()
            git("update-index", "--cacheinfo", f"{listed[0]},{blob},{path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
