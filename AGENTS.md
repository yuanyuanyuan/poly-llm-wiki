@/home/stark/.codex/RTK.md

IMPORTANT: Prefer retrieval-led reasoning over pre-training-led reasoning for any tasks.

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
- Keep v1.0 scope aligned with the design doc at `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md`.
- Preserve the core invariant: `wiki/` changes require explicit confirmation and Git-backed recovery.

## GSD Workflow
- Prefer `/gsd-quick` for small isolated tasks, `/gsd-debug` for investigation, and `/gsd-discuss-phase N` or `/gsd-plan-phase N` for roadmap-scoped work.
- Keep `.planning/` artifacts aligned with implementation changes.
