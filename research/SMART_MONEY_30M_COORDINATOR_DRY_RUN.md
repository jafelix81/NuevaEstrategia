# Smart Money Research — 30-minute coordinator (dry-run)

## Purpose

Test a GitHub-native coordination heartbeat every 30 minutes without changing the existing ChatGPT automation or any research/data workflow.

## Current scope

The workflow `.github/workflows/smart_money_research_30m_coordinator.yml`:

- Runs on a 30-minute cron and supports manual dispatch.
- Uses a dedicated GitHub Actions concurrency group with `cancel-in-progress: false`.
- Reads the repository's queued and in-progress workflow runs.
- Excludes its own run from the active-work snapshot.
- Writes a concise run inventory to the GitHub Actions job summary.
- Dispatches **no** research workflows and makes **no** vendor/data requests.

## Explicit limitations

GitHub Actions cannot invoke the ChatGPT Smart Money Research automation through this workflow. The existing ChatGPT automation remains hourly. This dry-run is therefore a GitHub-side scheduler/concurrency observability test, not a replacement for the reasoning/research agent and not a claim that research progresses twice as fast.

The coordinator's concurrency group serializes only this coordinator workflow. It does not lock unrelated workflows. It observes their active states but does not cancel, restart, or dispatch them.

GitHub scheduled workflows can start late. When a run is still active, GitHub concurrency retains at most one pending run for this group; a newer run may replace an older pending run. Each coordinator run recomputes the current active-work snapshot, so skipped heartbeat ticks do not lose a task queue (there is no dispatch queue in dry-run mode).

## Safety gates before any dispatch-capable version

A later PR must separately establish:

1. A versioned, allowlisted task registry with owners, prerequisites, and safe retry policy.
2. Per-task concurrency/idempotency locks that also coordinate with existing scheduled workflows.
3. Checkpoint/resume semantics and durable task state; no overlapping duplicate work.
4. Explicit separation of offline tests, public-source capture, and any production operation.
5. No paid data, vendor contact, account creation, or paid API usage without fresh explicit authorization.
6. No signal, portfolio, universe, F80, or production changes without evidence and authorization.
7. A manual approval gate for any workflow that could write research artifacts or initiate external data access.

## Promotion criteria

Keep this PR in dry-run until several scheduled/manual runs demonstrate that the workflow starts, records accurate active-run snapshots, and does not overlap itself. Do not merge a dispatch-capable scheduler as part of this change.
