# Pitfalls Research: PolyWiki

## Pitfall 1: Re-coupling the product to one editor
- **Warning signs**: Preview files only work inside one tool, or metadata starts depending on a plugin-specific format.
- **Prevention**: Keep preview batches as ordinary markdown plus JSON; test edits from shell and generic editors.
- **Phase**: Phase 1 and Phase 2

## Pitfall 2: Letting `confirm` bypass repository safety
- **Warning signs**: `confirm` ignores dirty `wiki/` changes, partial staging, or failed commits.
- **Prevention**: Make dirty-worktree detection a hard gate; test rollback paths as first-class behavior.
- **Phase**: Phase 3

## Pitfall 3: Overbuilding around LLM integration
- **Warning signs**: Core commands start requiring API keys, prompts, or provider-specific output assumptions.
- **Prevention**: Keep PolyWiki as a compiler around files and manifests; leave generation to external AI CLIs.
- **Phase**: Phase 1

## Pitfall 4: Using custom preview formats
- **Warning signs**: Humans or AI CLIs need special tooling just to review a batch.
- **Prevention**: Keep preview content as standard markdown files and store extra machine state only in manifest JSON.
- **Phase**: Phase 2

## Pitfall 5: Loose schema definitions
- **Warning signs**: Commands infer too much, error codes drift, or downstream automation has to guess field shapes.
- **Prevention**: Freeze Pydantic models early and make validation rules explicit in tests and docs.
- **Phase**: Phase 1 and Phase 3

## Pitfall 6: Diff baseline confusion
- **Warning signs**: Users expect to see "AI suggestion vs human edits" but the system only shows preview vs `wiki/`.
- **Prevention**: Document current behavior clearly in v1.0 and isolate future enhancements for richer diff modes.
- **Phase**: Phase 3

## Pitfall 7: Index regeneration drift
- **Warning signs**: `index.md` misses new pages, creates dead links, or overwrites useful structure unintentionally.
- **Prevention**: Keep deterministic regeneration rules and validate link coverage during `confirm`.
- **Phase**: Phase 3

## Pitfall 8: Under-testing filesystem and Git edges
- **Warning signs**: Happy-path unit tests pass while confirm/abort fail on real temp repos.
- **Prevention**: Treat integration tests with temporary Git repos as MVP requirements, not polish.
- **Phase**: Phase 4
