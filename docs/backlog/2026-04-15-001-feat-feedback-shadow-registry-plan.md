---
title: Feedback Shadow Registry
type: feat
status: merged
date: 2026-04-15
canonical: docs/backlog/2026-04-18-init-experience-gaps.md
merged_section: "Workstream B — FEED-01 Feedback Shadow Registry"
---

# Redirect: Feedback Shadow Registry Plan

本文件已并入唯一 canonical backlog：

- `docs/backlog/2026-04-18-init-experience-gaps.md`

请直接阅读其中的：

- `第 4 节 Workstream B — FEED-01 Feedback Shadow Registry`

## 合并后发生的关键变化

- 不再把本文件作为独立 backlog 执行。
- 不再在 PolyWiki 核心内实现直接 prompt injection。
- 不再假设可以在核心中内置 LLM provider。
- 继续保留的实现骨架是：
  - diff capture
  - pattern store
  - heuristic extractor
  - human supervision commands
  - vendor-neutral context artifact

如需继续实现，请以 canonical backlog 中的排序与边界为准。
