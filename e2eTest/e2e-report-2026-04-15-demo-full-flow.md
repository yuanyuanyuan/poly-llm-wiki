# PolyWiki E2E Test Report — Demo Full Flow

**Date**: 2026-04-15  
**Tester**: LLM AI (simulated real user)  
**Test Directory**: `poly-llm-wiki/demo`  
**PolyWiki Version**: 0.1.0  
**Python**: 3.13.7

---

## Summary

All core workflows (init → ingest → preview → manifest → diff → confirm → abort → cleanup) passed under real-user scenarios in the `demo/` directory. Git integration, dirty-tree protection, update path, HTML ingestion, and JSON error handling all behaved as expected.

---

## Pre-test Setup

```bash
cd poly-llm-wiki/demo
polywiki init .
git init && git config user.email "tester@polywiki.local" && git config user.name "PolyWiki Tester"
git add . && git commit -m "Initial commit"
```

---

## Scenario 1: Meeting Notes — Ingest → Edit Preview → Confirm ✅

**User action**: Write a meeting note, ingest it, edit the generated preview, then confirm.

```bash
cat > raw/2025-04-15-weekly-sync.md <<'EOF'
# 周同步会议

参会人：Alice、Bob、Carol
议程：Q2 发布计划、资源分配

我们需要在月底前完成 v2.1 的发布。Carol 负责文档，Bob 负责测试。
EOF

polywiki ingest raw/2025-04-15-weekly-sync.md --json
```

**Result**: `status: preview_ready`, `is_new: true`, `files_proposed: 1`

**Manual preview edit**:
```markdown
# 周同步会议

## Attendees
- Alice
- Bob
- Carol

## Summary
讨论 Q2 发布计划与资源分配，确定月底前完成 v2.1 发布。

## Decisions
- v2.1 发布日期锁定 4 月 30 日
- 测试资源优先保障核心链路

## Action Items
- [ ] Carol：4 月 18 日前完成发布文档初稿
- [ ] Bob：4 月 20 日前完成回归测试
```

**Confirm**:
```bash
polywiki confirm <batch-id> --json
```

**Result**: `status: applied`, `commit_hash: d7a2c33`, `files_written: 2`

---

## Scenario 2: Decision Doc — Ingest and Confirm Directly ✅

```bash
cat > raw/arch-decision.md <<'EOF'
# 技术架构决策：采用 SQLite 作为本地存储
...
EOF

polywiki ingest raw/arch-decision.md --json
polywiki confirm <batch-id> --json
```

**Result**: `status: applied`, `files_written: 2`

---

## Scenario 3: Temporary Note — Ingest then Abort ✅

```bash
cat > raw/temp-thoughts.md <<'EOF'
# 临时想法
...
EOF

polywiki ingest raw/temp-thoughts.md --json
polywiki abort <batch-id> --json
```

**Result**: `status: aborted`, `preview_deleted: true`, `wiki_restored: true`. Preview directory removed.

---

## Scenario 4: Dirty Working Tree Protection ✅

**User action**: Manually modify an existing wiki file before confirming a new batch.

```bash
# simulate dirty tree
echo "\n<!-- temp -->" >> wiki/meeting_2025_04_15_weekly_sync.md
polywiki confirm <batch-id> --json
```

**Result**: Blocked as expected.
```json
{
  "status": "error",
  "error_code": "dirty_working_tree",
  "message": "Uncommitted changes in wiki/. Please commit or stash before confirming."
}
```

After restoring the file (`git checkout -- wiki/`), confirm succeeded.

---

## Scenario 5: Update an Existing Wiki Page ✅

**User action**: Re-ingest the same raw file with new content.

```bash
# updated raw/2025-04-15-weekly-sync.md (added Dave)
polywiki ingest raw/2025-04-15-weekly-sync.md --json
```

**Result**: `is_new: false` (correctly identified as update). Diff showed changes against existing wiki. After editing preview and confirming, the wiki file was overwritten and a new Git commit was created.

---

## Scenario 6: HTML File Ingestion ✅

```bash
cat > raw/meeting-minutes.html <<'EOF'
<!DOCTYPE html>
<html>
<head><title>会议纪要</title></head>
<body>
<h1>4月16日技术评审</h1>
<p>参会人：Eve、Frank</p>
<p>结论：通过微服务拆分方案。</p>
</body>
</html>
EOF

polywiki ingest raw/meeting-minutes.html --json
polywiki confirm <batch-id> --json
```

**Result**: Plain text extracted from HTML, matched to `meeting` template, confirmed successfully.

---

## Scenario 7: Cleanup Stale Preview Batches ✅

**User action**: Simulate a 60-day-old preview batch and run cleanup.

```bash
mkdir -p .polywiki/preview/legacy-batch-001/wiki
echo '{"batch_id":"legacy-batch-001",...}' > .polywiki/preview/legacy-batch-001/manifest.json
touch -d "2025-02-01" .polywiki/preview/legacy-batch-001

polywiki cleanup --json
```

**Result**: `legacy-batch-001` deleted. Recent confirmed batches retained.

---

## Scenario 8: Error Handling & Edge Cases ✅

| Case | Command | Result | Exit Code |
|------|---------|--------|-----------|
| Empty raw directory | `ingest raw_empty --json` | `error_code: empty_raw` | 1 |
| Unsupported file | `ingest raw/binary.dat --json` | `error_code: empty_raw` | 1 |
| Non-existent batch diff | `diff nonexistent --json` | `error_code: preview_not_found` | 1 |
| Accidental batch abort | `abort <batch-id> --json` | `status: aborted` | 0 |

---

## Final Demo State

### Wiki File Tree
```
wiki/
├── decision_arch_decision.md
├── index.md
├── meeting_2025_04_15_weekly_sync.md
├── meeting_meeting_minutes.md
└── note_release_plan.md
```

### Auto-generated `wiki/index.md`
```markdown
# Index

- [[技术架构决策：采用 SQLite 作为本地存储]]
- [[周同步会议]]
- [[会议纪要]]
- [[发布计划 v2.1]]
```

### Git Log
```
d561773 [polywiki] confirm 8952ae15-...  (HTML minutes)
0fb9e12 [polywiki] confirm 8d9f1922-...  (Meeting update)
6bac360 [polywiki] confirm 3ffe9771-...  (Release plan)
2b0bfc1 [polywiki] confirm 6f2f350f-...  (Arch decision)
d7a2c33 [polywiki] confirm 6d8cea9a-...  (First meeting)
079ee33 Initial commit
```

### Preview Batches
5 confirmed preview batches retained in `.polywiki/preview/`. No stale orphan batches.

---

## Conclusion

**PASS** — All real-user scenarios executed in `poly-llm-wiki/demo` completed successfully. PolyWiki v0.1.0 is stable for the tested feature set.
