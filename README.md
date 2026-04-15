# PolyWiki

PolyWiki is a local-first, agent-native knowledge compiler. It turns curated `raw/` notes into editable preview batches of plain markdown, lets humans or AI CLIs review that preview, and only writes into canonical `wiki/` content after explicit confirmation and a Git-backed safety check.

## Requirements

- Python `3.12+`
- Git
- Linux / WSL / SSH-friendly shell environment

## Source Install

```bash
git clone <your-fork-or-repo-url> poly-llm-wiki
cd poly-llm-wiki
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e .[dev]
```

For repo-local development without installing, you can also run commands with:

```bash
PYTHONPATH=src python -m polywiki --help
```

## Quickstart

Initialize a project:

```bash
polywiki init demo
cd demo
git init
git config user.email "polywiki@example.com"
git config user.name "PolyWiki"
git add .
git commit -m "initial"
```

Add raw notes and compile them into a preview batch:

```bash
cat > raw/meeting.md <<'EOF'
# Weekly Sync

Attendees: Alice, Bob
Agenda: Launch blockers
EOF

polywiki ingest raw/meeting.md --json
```

Inspect and validate the preview batch:

```bash
polywiki manifest <batch-id> --json
polywiki diff <batch-id>
```

After reviewing or editing `.polywiki/preview/<batch-id>/wiki/*.md`, confirm the batch into `wiki/`:

```bash
polywiki confirm <batch-id> --json
git log --oneline --max-count=3
```

Discard a preview batch you no longer want:

```bash
polywiki abort <batch-id> --json
```

Clean orphan preview batches older than the default 30-day retention window:

```bash
polywiki cleanup --json
polywiki cleanup --days 45
```

## JSON Contract

Primary commands support stable `--json` envelopes:

- Success payloads keep command-specific `status` values such as `preview_ready`, `manifest_ready`, `diff_ready`, `applied`, `aborted`, and `cleanup_complete`.
- Error payloads always include `status`, `error_code`, and `message`, plus optional `details` when structured diagnostics are available.

Example error:

```json
{
  "status": "error",
  "error_code": "dirty_working_tree",
  "message": "Uncommitted changes in wiki/. Please commit or stash before confirming."
}
```

## Demo

Run the terminal-first demo script from the repo root:

```bash
bash scripts/demo.sh
```

The script:

- Creates a temp workspace
- Initializes a demo PolyWiki project
- Seeds Git
- Compiles raw notes into a preview batch
- Simulates a preview edit
- Validates, diffs, and confirms the batch

Use `bash scripts/demo.sh --help` to see options.
