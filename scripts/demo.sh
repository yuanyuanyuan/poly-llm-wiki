#!/usr/bin/env bash
set -euo pipefail

show_help() {
  cat <<'EOF'
Usage: bash scripts/demo.sh [--workdir PATH] [--python PYTHON]

Runs a terminal-first PolyWiki demo in a temporary workspace.

Options:
  --workdir PATH   Reuse or create the parent workspace at PATH
  --python PYTHON  Python interpreter to use (default: python3)
  --help           Show this message
EOF
}

PYTHON_BIN="python3"
WORKDIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --workdir)
      WORKDIR="$2"
      shift 2
      ;;
    --python)
      PYTHON_BIN="$2"
      shift 2
      ;;
    --help|-h)
      show_help
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      show_help >&2
      exit 1
      ;;
  esac
done

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$REPO_ROOT/src${PYTHONPATH:+:$PYTHONPATH}"

if [[ -z "$WORKDIR" ]]; then
  WORKDIR="$(mktemp -d -t polywiki-demo-XXXXXX)"
else
  mkdir -p "$WORKDIR"
fi

PROJECT_ROOT="$WORKDIR/demo-wiki"

run_polywiki() {
  "$PYTHON_BIN" -m polywiki "$@"
}

extract_json_field() {
  local field="$1"
  "$PYTHON_BIN" -c 'import json, sys; print(json.load(sys.stdin)[sys.argv[1]])' "$field"
}

extract_page_path() {
  "$PYTHON_BIN" -c 'import json, sys; print(json.load(sys.stdin)["pages"][0]["path"])'
}

echo "==> Demo workspace: $WORKDIR"
echo "==> Initializing project"
(cd "$WORKDIR" && run_polywiki init demo-wiki --json >/dev/null)

cd "$PROJECT_ROOT"
git init >/dev/null
git config user.email "polywiki@example.com"
git config user.name "PolyWiki"
git add .
git commit -m "initial" >/dev/null

cat > raw/meeting.md <<'EOF'
# Pricing Review

Attendees: Alice, Bob
Agenda: Q2 pricing rollout
Action: publish the new wiki summary
EOF

echo "==> Ingesting raw notes"
INGEST_OUTPUT="$(run_polywiki ingest raw/meeting.md --json)"
echo "$INGEST_OUTPUT"
BATCH_ID="$(printf '%s' "$INGEST_OUTPUT" | extract_json_field batch_id)"
PAGE_PATH="$(printf '%s' "$INGEST_OUTPUT" | extract_page_path)"
PREVIEW_FILE=".polywiki/preview/$BATCH_ID/$PAGE_PATH"

echo "==> Simulating preview refinement"
cat > "$PREVIEW_FILE" <<'EOF'
# Pricing Review

## Summary

Q2 pricing rollout is approved for publication.

## Key Points

- Publish the rollout summary in the canonical wiki.
- Keep the index entry up to date.
EOF

echo "==> Validating manifest"
run_polywiki manifest "$BATCH_ID" --json

echo "==> Preview diff"
run_polywiki diff "$BATCH_ID"

echo "==> Confirming batch"
run_polywiki confirm "$BATCH_ID" --json

echo "==> Resulting wiki files"
find wiki -maxdepth 2 -type f | sort

echo "==> Recent git history"
git log --oneline --max-count=2

echo "==> Demo complete"
echo "Workspace retained at: $WORKDIR"
