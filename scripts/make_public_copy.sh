#!/bin/bash
# Make a copy of this repository that is safe to publish.
#
#   scripts/make_public_copy.sh DESTINATION
#
# The copy has the same versions (main and every tag) with each agreement text that
# is not an SEC exhibit removed from every version. Such texts were part of the
# repository up to v3 and must not be published (see "Reuse terms by source" in
# docs/DATA_ACCESS.md). Passages from those texts quoted in the lawyer review sheet
# keep their rows but lose their words (scripts/strip_local_excerpts.py). This
# repository itself is never changed. Running the script again on a fresh destination
# gives the same commits, so a later version can be pushed on top of an earlier copy.
#
# PUBLIC_EMAIL, if set, replaces the author, committer and tagger email of every
# version in the copy (for example a GitHub no-reply address), so the copy does not
# publish this computer's login and name.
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
echo "Removing $(wc -l < "$LIST" | tr -d ' ') local-only texts and their review-sheet excerpts from every version"
filter="python3 '$SOURCE/scripts/strip_local_excerpts.py'"
if [[ -s "$LIST" ]]; then
  filter="git rm -q --cached --ignore-unmatch --pathspec-from-file='$LIST' && $filter"
fi
identity=()
if [[ -n "${PUBLIC_EMAIL:-}" ]]; then
  export PUBLIC_EMAIL
  identity=(--env-filter 'export GIT_AUTHOR_EMAIL="$PUBLIC_EMAIL" GIT_COMMITTER_EMAIL="$PUBLIC_EMAIL"')
fi
FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch --force ${identity[@]+"${identity[@]}"} \
  --index-filter "$filter" --tag-name-filter cat -- --all > /dev/null
if [[ -n "${PUBLIC_EMAIL:-}" ]]; then
  for tag in $(git tag); do
    GIT_COMMITTER_NAME="$(git for-each-ref --format='%(taggername)' "refs/tags/$tag")" \
    GIT_COMMITTER_EMAIL="$PUBLIC_EMAIL" \
    GIT_COMMITTER_DATE="$(git for-each-ref --format='%(taggerdate:raw)' "refs/tags/$tag")" \
      git tag -a -f -m "$(git for-each-ref --format='%(contents)' "refs/tags/$tag")" "$tag" "$tag^{commit}" > /dev/null
  done
fi
git for-each-ref --format='%(refname)' refs/original/ | xargs -n 1 git update-ref -d
git reflog expire --expire=now --all
git gc --prune=now --quiet
rm -f "$LIST"
if [[ -n "$(local_texts)" ]]; then
  echo "Some local-only texts are still in the copy's history; do not publish it." >&2
  exit 1
fi
cp "$SOURCE/scripts/hooks/pre-push" .git/hooks/pre-push
chmod +x .git/hooks/pre-push
echo "Public copy ready at $DEST: $(git tag | tr '\n' ' ')and main, with the publishing guard installed."
