# A stale desktop conversation catalog: case study

This case documents an observed ChatGPT/Codex desktop history mismatch on Windows (27 November 2026). A conversation deleted remotely continued to appear in the desktop sidebar. A row remained in the local SQLite `local_thread_catalog` with `missing_candidate = 0`. Resetting the Windows app did not remove the reference because the separate `~/.codex` data directory survived.

The exact product sync algorithm is not public. The hypothesis is that the deleted, older conversation was not covered by the effective recent-history reconciliation scan. This is an inference from the observed state, not a confirmed product root cause.

## Observed recovery

With the application closed, the database passed `PRAGMA quick_check`. A consistent backup was created, the ChatGPT source (`host_id`) was identified, and only that source's catalog, scan, coverage and sync rows were cleared in a transaction. The catalog revision was incremented. A second integrity check returned `ok`. The operation removed 112 catalog references, 9 history-coverage records and 1 sync-state record; unrelated sources and remote messages were untouched. The deleted item did not return after a rebuild.

These are observations from one Windows environment, not a general-purpose repair instruction. **Do not run the sample against a real product database.** Internal schema and sync behavior can change; a local reset can also temporarily hide valid entries until the catalog repopulates.

## Product proposal

1. Offer a user-facing **Rebuild local conversation index** action with an automatic backup and clear progress/result reporting.
2. Reconcile historical pages beyond the recent window, with bounded pagination and resumable coverage markers.
3. Treat a confirmed remote deletion differently from a transient fetch failure. Remove a local reference only after an authoritative absence signal or repeat confirmation.
4. Commit source-scoped catalog changes and revision updates atomically. Preserve all other sources and validate database integrity.
5. Exercise the same contract on Windows and macOS, including app reset and restart behavior.

## Synthetic demonstration

`demo.py` uses a deliberately simplified schema and fake conversation IDs. It models why a recent-only scan can leave an old deleted row, then applies a full, source-scoped reconciliation. It does **not** connect to or modify ChatGPT, Codex, or a real `codex.db`.

```sh
python demo.py
python -m unittest discover -s tests -v
```

## Issue-ready summary

**Title:** [Windows Desktop] Deleted older ChatGPT conversation persists in local sidebar catalog

**Actual:** A remotely deleted older conversation remained in the desktop sidebar after an app reset. Its `local_thread_catalog` row had `missing_candidate = 0`.

**Expected:** Once remote deletion is confirmed, the desktop catalog removes the local reference, regardless of conversation age.

**Evidence:** The Windows local catalog at `~/.codex/sqlite/codex.db` survived an app reset. A guarded, backed-up, ChatGPT-source-scoped catalog rebuild resolved the issue. Integrity check was `ok` before and after; unrelated sources were unchanged. No personal database or account identifiers are included.

**Hypothesis:** The record was outside effective recent-history reconciliation coverage. The client may require a complete historical pass or an authoritative deletion signal.

**Suggested fix:** A safe local index rebuild plus periodic historical reconciliation, with transactional and source-scoped writes. A synthetic model and tests are included in this repository.

**Further diagnostics requested:** Product version, sync traces, and schema details needed to confirm the hypothesis can be supplied in sanitized form if the team identifies the appropriate collection method.
