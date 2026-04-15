# Stack Research: PolyWiki

## Recommendation

PolyWiki should ship as a Python CLI application with a thin dependency surface:

- **Runtime**: Python 3.12+
- **CLI framework**: `typer`
- **Validation/models**: `pydantic`
- **YAML parsing**: `PyYAML`
- **Terminal presentation**: `rich`
- **Filesystem/process orchestration**: Python stdlib (`pathlib`, `shutil`, `subprocess`, `uuid`, `json`)
- **Testing**: `pytest`

## Why this stack fits

### `typer`
- Strong fit for multi-command CLIs with typed options and `--help` ergonomics.
- Keeps command handlers readable for `init`, `ingest`, `manifest`, `diff`, `confirm`, and `abort`.
- Lets JSON mode stay explicit instead of hidden inside shell scripts.

### `pydantic`
- Good match for the frozen `manifest.json` and `AGENTS.md`-derived config contracts.
- Makes schema validation, missing-field inference, and structured error output predictable.
- Supports future DSL evolution without forcing handwritten validators everywhere.

### `PyYAML`
- Sufficient for MVP parsing of structured `AGENTS.md` YAML.
- Keeps the dependency surface smaller than adopting a more opinionated config system.
- If comment-preserving edits become required later, that can be a conscious v1.1+ upgrade.

### `rich`
- Helps with readable CLI banners, warnings, tables, and diff summaries while keeping text mode possible.
- Useful for human-facing output without interfering with `--json`.

### Python stdlib for file and Git orchestration
- `pathlib` keeps path handling portable.
- `shutil.copytree` matches the design doc’s confirm flow directly.
- `subprocess` is enough for `git status`, `git add`, `git commit`, and rollback commands without a Git wrapper dependency.
- `uuid` and `json` cover batch IDs and manifest persistence cleanly.

### `pytest`
- Strong fit for unit tests around manifest validation and temp-directory integration tests around `confirm` / `abort`.

## Suggested package boundaries

1. `polywiki.cli` — Typer app and command entrypoints
2. `polywiki.config` — global/project settings and `AGENTS.md` loading
3. `polywiki.ingest` — raw discovery, heuristics, preview generation
4. `polywiki.manifest` — schema validation, warning/error generation, field inference
5. `polywiki.apply` — diff, confirm, abort, index regeneration, Git integration
6. `polywiki.models` — shared Pydantic models and error envelopes

## What not to use first

- **GitPython** — unnecessary abstraction for the MVP’s small set of Git commands.
- **A database** — filesystem + Git already define the source of truth.
- **Editor SDKs** — would prematurely re-couple the product to specific tools.
- **Built-in LLM SDKs** — violates the product’s provider-agnostic boundary.

## Confidence

- **High**: Python CLI + Typer + stdlib orchestration
- **High**: Pydantic for schema validation and JSON contracts
- **Medium**: `rich` as the only presentation helper; can be reduced if plain text output proves sufficient
- **Medium**: `PyYAML` remains enough as long as v1.0 only parses rather than rewrites user-authored comments
