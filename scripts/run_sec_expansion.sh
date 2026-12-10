#!/usr/bin/env bash
# Expand the SEC part of the corpus end to end: parallel discovery, merge, audit,
# registry, collection, manifest, reports and index. Safe to re-run: every stage
# resumes from what is already on disk and downloads nothing twice.
#
#   CLAUSEMAP_SEC_USER_AGENT="ClauseMap you@your-domain" scripts/run_sec_expansion.sh
#
# The SEC asks automated clients to identify themselves with a name and contact email
# and to stay at or below 10 requests per second in total. This script never stores
# the identity; it reads it from the environment. WORKERS discovery processes each
# wait DELAY seconds between their own requests; DELAY defaults to WORKERS / 9, a
# combined ceiling of 9 requests per second however many processes run.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -z "${CLAUSEMAP_SEC_USER_AGENT:-}" && -t 0 ]]; then
  # Asked for at the keyboard so the address is typed by its owner and kept only in
  # this process's memory.
  echo "The SEC asks automated downloads to carry a contact email."
  read -r -p "Type your email address and press Enter: " contact_email
  if [[ "$contact_email" != *@*.* ]]; then
    echo "That does not look like an email address. Nothing was downloaded." >&2
    exit 2
  fi
  export CLAUSEMAP_SEC_USER_AGENT="ClauseMap $contact_email"
fi
if [[ -z "${CLAUSEMAP_SEC_USER_AGENT:-}" ]]; then
  echo "Set CLAUSEMAP_SEC_USER_AGENT to a name and contact email, for example:" >&2
  echo "  CLAUSEMAP_SEC_USER_AGENT=\"ClauseMap you@your-domain\" scripts/run_sec_expansion.sh" >&2
  exit 2
fi
if [[ "$CLAUSEMAP_SEC_USER_AGENT" != *" "*"@"* ]]; then
  echo "CLAUSEMAP_SEC_USER_AGENT needs a name and a contact email, for example \"ClauseMap you@your-domain\"." >&2
  exit 2
fi
case "$CLAUSEMAP_SEC_USER_AGENT" in
  *your-domain*|*example.com*|*YOUR_EMAIL*)
    echo "Replace the placeholder in CLAUSEMAP_SEC_USER_AGENT with your own contact email." >&2
    exit 2 ;;
esac

PYTHON=${PYTHON:-.venv/bin/python}
TARGET=${TARGET:-400}        # agreements wanted per category (a category may set a lower one)
PAGES=${PAGES:-30}           # search-result pages (100 hits each) read per query
START=${START:-2010-01-01}   # earliest filing date searched
WORKERS=${WORKERS:-6}        # search processes run side by side
DELAY=${DELAY:-$(awk -v w="$WORKERS" 'BEGIN { printf "%.2f", w / 9 }')}   # seconds between one process's requests
if ! awk -v w="$WORKERS" -v d="$DELAY" 'BEGIN { exit !(w >= 1 && w == int(w) && d + 0 >= w / 10) }'; then
  echo "WORKERS must be a whole number, and DELAY at least WORKERS / 10 seconds, to stay within the SEC's limit." >&2
  exit 2
fi
# Governing laws looked for specifically, and how many agreements per category and law.
# Set LAWS="" to skip this part.
LAWS=${LAWS-india england singapore hong_kong australia}
LAW_TARGET=${LAW_TARGET:-12}
SHARDS=corpus/cache/discovery
LOGS=corpus/logs
mkdir -p "$SHARDS" "$LOGS"

# A long run must not be cut short by the computer going to sleep (macOS). Started in
# a subshell so it is not one of this script's jobs, which the progress loop waits on.
if command -v caffeinate >/dev/null 2>&1; then
  (caffeinate -i -w $$ >/dev/null 2>&1 &)
fi
law_flags=()
for law in $LAWS; do
  law_flags+=(--governing-law "$law")
done

count_candidates() {
  "$PYTHON" - "$SHARDS" <<'PY'
import csv, glob, sys
total = 0
for path in glob.glob(sys.argv[1] + "/*.csv"):
    with open(path, newline="", encoding="utf-8") as handle:
        total += sum(1 for _ in csv.DictReader(handle))
print(total)
PY
}

echo "== 1/6 Preparing per-category shards"
"$PYTHON" scripts/shard_sec_candidates.py split
before=$(count_candidates)

# The agreement types to search, in the order the configuration lists them.
CATEGORIES=()
while IFS= read -r category; do
  CATEGORIES+=("$category")
done < <("$PYTHON" -c 'import json
for item in json.load(open("corpus/categories.json"))["categories"]:
    if item["source"] == "sec_edgar":
        print(item["id"])')
if [[ ${#CATEGORIES[@]} -eq 0 ]]; then
  echo "No SEC agreement types were found in corpus/categories.json." >&2
  exit 1
fi

# Each process takes the next type nobody has taken yet. Making a folder either
# succeeds or fails as one step, so two processes can never take the same type and
# write to the same shard.
CLAIMS=corpus/cache/discovery-claims
rm -rf "$CLAIMS"
mkdir -p "$CLAIMS"

run_worker() {
  local number=$1
  local category
  for category in "${CATEGORIES[@]}"; do
    mkdir "$CLAIMS/$category" 2>/dev/null || continue
    "$PYTHON" scripts/discover_sec_contracts.py --category "$category" \
      --output "$SHARDS/$category.csv" --resume --target "$TARGET" \
      --pages-per-query "$PAGES" --start-date "$START" --delay "$DELAY" \
      >> "$LOGS/discovery-worker-$number.log" 2>&1 \
      || echo "   worker $number: $category stopped early; see $LOGS/discovery-worker-$number.log"
    # Then the same agreement type under each target governing law. It writes to
    # the same shard, so it runs after the general search, never beside it.
    if [[ ${#law_flags[@]} -gt 0 ]]; then
      "$PYTHON" scripts/discover_sec_contracts.py --category "$category" \
        --output "$SHARDS/$category.csv" --resume "${law_flags[@]}" --law-target "$LAW_TARGET" \
        --pages-per-query "$PAGES" --start-date "$START" --delay "$DELAY" \
        >> "$LOGS/discovery-worker-$number.log" 2>&1 \
        || echo "   worker $number: $category (governing-law search) stopped early; see $LOGS/discovery-worker-$number.log"
    fi
  done
}

echo "== 2/6 Searching SEC EDGAR in $WORKERS processes (this is the long step; $before candidates so far)"
number=1
while [[ $number -le $WORKERS ]]; do
  run_worker "$number" &
  number=$((number + 1))
done
while [[ -n "$(jobs -rp)" ]]; do
  sleep 60
  echo "   $(date +%H:%M)  $(count_candidates) candidates found"
done
wait
after=$(count_candidates)
echo "   discovery finished: $((after - before)) new candidates"
if [[ "$after" -eq 0 ]]; then
  echo "The search found no candidates at all. Last lines of the discovery logs:" >&2
  tail -n 5 "$LOGS"/discovery-worker-*.log >&2 || true
  exit 1
fi
if [[ "$after" -eq "$before" ]]; then
  echo "   nothing new this time; finishing the later stages for the candidates already found"
fi

echo "== 3/6 Merging, screening and registering candidates"
"$PYTHON" scripts/shard_sec_candidates.py merge
"$PYTHON" scripts/audit_sec_candidates.py
# The audit may re-file an agreement under the type it names itself as, so a
# category can hold a few more than the per-category search target.
"$PYTHON" scripts/build_registry.py --per-category "$((TARGET + 150))"

echo "== 4/6 Writing agreement text (served from the verified download cache)"
"$PYTHON" scripts/collect.py --source-kind sec_edgar --delay 0.12 | tail -n 3
"$PYTHON" scripts/prune_documents.py

echo "== 5/6 Rebuilding the manifest and reports"
"$PYTHON" scripts/build_corpus_manifest.py
"$PYTHON" scripts/validate_manifest.py || echo "   manifest validation reported problems; review before committing"

echo "== 6/6 Rebuilding the search index"
"$PYTHON" -m clausemap.cli build > /dev/null
"$PYTHON" scripts/report_corpus_audit.py > /dev/null || true
"$PYTHON" scripts/report_collection.py > /dev/null || true
"$PYTHON" - <<'PY'
import csv, collections
rows = [row for row in csv.DictReader(open("corpus/manifest.csv", encoding="utf-8"))
        if row["extraction_status"].startswith("success")]
print(f"Done. {len(rows)} agreements are now in the corpus:")
for label, count in collections.Counter(row["source_category_label"] for row in rows).most_common():
    print(f"  {count:5d}  {label}")
PY
