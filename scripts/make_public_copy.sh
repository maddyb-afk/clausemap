#!/bin/bash
# Make a copy of this repository that is safe to publish.
#
#   scripts/make_public_copy.sh DESTINATION
#
# The copy has the same versions (main and every tag) with each agreement text that
# is not an SEC exhibit removed from every version. Such texts were part of the
# repository up to v3 and must not be published (see "Reuse terms by source" in
# docs/DATA_ACCESS.md). This repository itself is never changed. Running the script
# again on a fresh destination gives the same commits, so a later version can be
# pushed on top of an earlier public copy.
set -euo pipefail
SOURCE=$(cd "$(dirname "$0")/.." && pwd)
DEST=${1:?usage: scripts/make_public_copy.sh DESTINATION}
if [[ -e "$DEST" ]]; then
  echo "$DEST already exists; give a folder that does not exist yet." >&2
  exit 1
fi
SEC_EXHIBIT='--[0-9]{10}-[0-9]{2}-[0-9]{6}--ex-[a-z0-9-]+\.md$'

local_texts() {
  git log --all --name-only --format= -- corpus/documents | grep '\.md$' | grep -v -E -- "$SEC_EXHIBIT" | sort -u || true
}

git clone --quiet --no-local --branch main "$SOURCE" "$DEST"
cd "$DEST"
git remote remove origin          # keep main and the tags only, and never push back here by mistake
LIST=$(mktemp)
local_texts > "$LIST"
if [[ -s "$LIST" ]]; then
  echo "Removing $(wc -l < "$LIST" | tr -d ' ') local-only texts from every version of the copy"
  FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch --force \
    --index-filter "git rm -q --cached --ignore-unmatch --pathspec-from-file='$LIST'" \
    --tag-name-filter cat -- --all > /dev/null
  git for-each-ref --format='%(refname)' refs/original/ | xargs -n 1 git update-ref -d
  git reflog expire --expire=now --all
  git gc --prune=now --quiet
fi
rm -f "$LIST"
if [[ -n "$(local_texts)" ]]; then
  echo "Some local-only texts are still in the copy's history; do not publish it." >&2
  exit 1
fi
cp "$SOURCE/scripts/hooks/pre-push" .git/hooks/pre-push
chmod +x .git/hooks/pre-push
echo "Public copy ready at $DEST: $(git tag | tr '\n' ' ')and main, with the publishing guard installed."
