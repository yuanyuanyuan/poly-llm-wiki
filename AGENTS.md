@/home/stark/.codex/RTK.md

IMPORTANT: Prefer retrieval-led reasoning over pre-training-led reasoning for any tasks.
IMPORTANT: 用户可见回复默认使用简体中文。

# Agent Reach — Usage Rules

This environment has [Agent Reach](https://github.com/Panniantong/Agent-Reach) installed, providing CLI/MCP access to 17 platforms (GitHub, YouTube, Bilibili, Reddit, V2EX, Twitter/X, XiaoHongShu, Weibo, Douyin, LinkedIn, WeChat public articles, RSS, etc.).

## Priority vs. native web search tools
- **Native `SearchWeb` / `FetchURL` first**: For general web search, quick fact checks, latest news, academic/technical docs, always prefer the built-in search tools.
- **Agent Reach as enhancement/fallback**: Switch to Agent Reach when native search fails to cover the platform or delivers poor results.

## When to use Agent Reach
| Scenario | Recommended tool | Notes |
|----------|------------------|-------|
| XiaoHongShu, Weibo, Douyin, Bilibili, Xueqiu | `mcporter` or dedicated CLI | Native search rarely covers Chinese social media |
| Twitter/X search / tweets | `xreach` / `twitter` | Requires `twitter-cookies` to be configured first |
| Reddit posts / comments | `rdt` | May need proxy on servers |
| V2EX hot / nodes | `curl` public API | Zero config |
| Deep GitHub ops (search repos, issues, PRs, code) | `gh` CLI | More structured than generic search; can perform actions |
| YouTube / Bilibili subtitle extraction | `yt-dlp` | Native search cannot extract subtitles |
| Xiaoyuzhou podcast transcription | `~/.agent-reach/tools/xiaoyuzhou/transcribe.sh` | Requires Groq API key |
| WeChat public articles | Jina Reader / Exa | Dedicated reading channel |
| Any web page deep reading | `curl -s "https://r.jina.ai/URL"` | Often better than raw fetch for long articles |
| Code/technical semantic search | `mcporter call 'exa.web_search_exa(...)'` | Good for finding concrete implementations |
| RSS/Atom feeds | `feedparser` / `curl` | Not supported by native search |

## Usage principles
1. **Avoid duplicate calls**: If native search already returned a satisfactory result, do not invoke Agent Reach again; and vice versa.
2. **Check availability first**: Run `agent-reach doctor` when unsure about channel status.
3. **Workspace isolation**: Put temporary outputs in `/tmp/` and persistent data in `~/.agent-reach/`. **Never** clone repos or create Agent Reach files inside the current project workspace.
4. **Configure on demand**: Optional channels (Twitter, XiaoHongShu, LinkedIn, etc.) require user-provided cookies/API keys. Do not attempt unauthorized login workarounds.
5. **Ask the user when ambiguous**: If the user simply says "search" without specifying a platform, use native search first. If the user explicitly mentions any platform above, use Agent Reach directly.

## PolyWiki Context
- Read `.planning/PROJECT.md`, `.planning/REQUIREMENTS.md`, `.planning/ROADMAP.md`, and `.planning/STATE.md` before making phase-level decisions.
- Use `CLAUDE.md` as the detailed AI context handbook and `docs/README.md` as the documentation landing page.
- Use `docs/design/` as the canonical design-doc root; do not introduce new canonical links to legacy design paths.
- Keep v1.0 scope aligned with the design doc at `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md`.
- Preserve the core invariant: `wiki/` changes require explicit confirmation and Git-backed recovery.

## GSD Workflow
- Prefer `/gsd-quick` for small isolated tasks, `/gsd-debug` for investigation, and `/gsd-discuss-phase N`, `/gsd-plan-phase N`, or `/gsd-execute-phase N` for roadmap-scoped work.
- Keep `.planning/` artifacts aligned with implementation changes.
- Do not create Git commits unless the user explicitly asks for commits in this session.

## Identity
- Identity and repository-boundary definitions live in `rules/meta/01-identity.md`.
- This file is the concise runtime contract; use `CLAUDE.md` for deeper rationale and onboarding context.
- The current source repository is `poly-llm-wiki`, the PolyWiki tool仓库. A PolyWiki 实例仓库 is a separate repo or directory containing `.polywiki/`, `raw/`, and/or `wiki/`.

## Core Principles
- **Simplicity first**: implement the smallest change that satisfies the request.
- **Surgical changes**: touch only files required by the task; mention unrelated issues instead of fixing them opportunistically.
- **Retrieval-led reasoning**: read local ground truth before relying on memory.
- **Verification loop**: define success criteria, run targeted checks, and record what passed.
- **Toolchain neutrality**: rules describe required outcomes, not a single AI CLI implementation.

## Context Awareness: Tool vs Instance
Before any file operation, classify the current working directory:

- **`poly-llm-wiki` 工具仓库**：contains `src/polywiki/`, `tests/`, `rules/`, `docs/`, or `pyproject.toml`; work focuses on CLI source, tests, rules, docs, and planning artifacts.
- **PolyWiki 实例仓库**：contains `.polywiki/` plus `raw/` or `wiki/`; work touches user data and requires stronger confirmation.
- **未知仓库**：neither tool nor instance signals are present; stop before file writes, deletes, moves, or Git operations and explicitly ask the user to confirm the workspace.
- **Mixed signals**：tool and instance signals both appear; stop and ask for clarification before proceeding.

实例仓库、高风险目录、`wiki/` writes, destructive filesystem actions, and Git history operations require explicit confirmation before execution.

## Rule Loading Protocol
1. Read `rules/CHECKLIST.md` to identify the workflow.
2. Read `rules/meta/*.md` before task-specific rules.
3. Load task-specific rule directories using the Scene Mapping in `CLAUDE.md`.
4. If a task-specific directory does not exist yet in this phase, fall back to `rules/dev/*.md` and state the fallback.
5. If a roadmap phase has a matching `rules/phases/<phase>.md`, load it as an additional rule source.
6. If rules conflict, prefer the more specific rule; if uncertainty remains, stop and ask the user.

## Feedback Protocol
1. After changes, self-check against the relevant rule files and task acceptance criteria.
2. Use `rules/meta/05-impact-assessment.md` to classify impact as Small, Medium, Large, or Critical.
3. Large/Critical changes, instance-repo work, `wiki/` writes, and risky Git operations require stronger review; Critical work also requires human confirmation.
4. If a bug or process failure occurs, decide whether it is an isolated mistake or a rules gap; update `rules/` when the rule itself is deficient.
5. When the Harness suite is present in the current clone, use `python scripts/harness/run.py --pre <workflow>` for deterministic preflight checks.

## Safety Guardrails
- `wiki/` writes require explicit confirmation and Git-backed recovery.
- 删除、重置、force-push、覆盖用户内容、批量移动文件等破坏性操作前必须显式确认。
- Do not commit secrets, `.env`, credentials, user private data, caches, or large binaries.
- Do not send PolyWiki 实例内容 to third-party pastebins, gists, external debugging services, or unrelated APIs without explicit user approval.
- For `sensitive/` directories or files likely to contain private data/API keys, require double confirmation before reading.
- When different AIs or rules disagree, user explicit confirmation wins; if the user is unavailable, choose the conservative path and pause high-risk work.


<claude-mem-context>
# Memory Context

# [poly-llm-wiki] recent context, 2026-04-18 7:18pm GMT+8

Legend: 🎯session 🔴bugfix 🟣feature 🔄refactor ✅change 🔵discovery ⚖️decision
Format: ID TIME TYPE TITLE
Fetch details: get_observations([IDs]) | Search: mem-search skill

Stats: 1 obs (165t read) | 16,837t work | 99% savings

### Apr 18, 2026
5 7:08p ✅ Phase 08 验证请求：QUAL-02 gap 闭合确认

Access 17k tokens of past work via get_observations([IDs]) or mem-search skill.
</claude-mem-context>