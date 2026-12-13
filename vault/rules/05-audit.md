---
name: Audit
description: Audit log structure, entry fields, operation types, append discipline, checks
type: procedural
importance: 0.95
decay_after: never
topics: [audit, traceability, yaml, append]
---

# Audit

## 1. Principle

**Every write operation leaves a trace in the audit.** The audit is the
infrastructure that makes the system trustworthy and traceable.

**The audit log is append-only, also with respect to others:** add your own
entries; never edit another writer's entry, delete an entry (add a correcting
one instead) or overwrite a day's file.

## 2. File structure

**Path:** `audit/YYYY-MM-DD.yaml`. One file per day, a YAML list of entries.

**Companion file.** If the day's file does not parse or another writer uses a
different layout, write your entry to `audit/YYYY-MM-DD-<suffix>.yaml` (for
example for a loop run) and do not repair the main file.

## 3. Entry fields

```yaml
- id: <PREFIX>-<ROLE>-<YYYY-MM-DD>-<SHORT>
  ts: 'YYYY-MM-DDTHH:MM:SS+ZZ:ZZ'
  agent: <role>
  op: <OPERATION TYPE>
  target:
    - <file or directory written>
  reason: >-
    Why this operation was done. One paragraph.
  evidence: >-
    Evidence: command and result, measurement, file read.
  method: >-
    How the evidence was obtained.
  control: >-
    Which gates were respected (HALT check, mutation gate, channel gate).
  notes: >-
    Free remarks, open questions, calibration tags.
  importance: 0.0-1.0
  rollback: >-
    How the operation can be undone, if it can.
```

Skeleton: [../templates/audit-entry.yaml](../templates/audit-entry.yaml).

Required: `id`, `ts`, `agent`, `op`, `target`, `reason`, `evidence`.
Recommended: `method`, `control`, `rollback`. Optional: `notes`, `importance`.

**`target` paths.** A path inside the vault is written relative to the vault
root (`rules/INDEX.md`); a path outside the vault is absolute.

### 3.1 `ts` is measured, not guessed

Read the clock at the moment you write the entry. The timestamp is an ISO 8601
time with the offset for `{{TIMEZONE}}`.

**The order never changes: audit first, then the audit's `ts` into the report,
then the channel message**, so that all three carry the same time.

## 4. Operation types

`MEMORY_WRITE`, `MEMORY_DELETE`, `INDEX_UPDATE`, `ROTATION` (channel archived),
`LESSON_PROMOTED`, `LESSON_EXPIRED`, `AGENT_HANDOVER`, `ROLE_CHANGE`,
`RULE_INSTALL`, `PRIMER_UPDATE`, `TAKEOVER` (a role took over from another
session or runtime, or a new vault was set up), `RUNTIME_HANDOFF`, `LOOP_START`,
`LOOP_END`, `OUTCOME`, `SECURITY_FINDING`, `HALT_SET`, `HALT_CLEARED` and
`SCRATCH_CLEANUP`. New types may be added, but use an existing one when it fits:
the type is a search key.

## 5. Writing discipline

### 5.1 Append, never overwrite

Stage the entry in a temporary file, append it with
`cat <stage> >> audit/YYYY-MM-DD.yaml`, then remove the staged file (a quoted
heredoc is also safe for a short entry).

### 5.2 Semantic checks, not only a linter

A parser's "ok" does not prove the right keys. Check each time:

1. The new entry starts a line with `- id:`; its field lines are indented by two
   spaces and the items under `target` by four.
2. The keys are the template's: all required keys (`id`, `ts`, `agent`, `op`,
   `target`, `reason`, `evidence`) are there, with no extra keys and no stray
   `---` or `--` prefixes.
3. `ts` matches the clock reading you just took.
4. If a YAML parser is available, the file parses and the last entry has the
   expected keys.

If the extras are installed, `audit_append.py` does the append, reads the clock
and enforces the required fields; otherwise append by hand.

## 6. Reading the audit

Search by type (`grep -l "MEMORY_WRITE" audit/*.yaml`) or read one day
(`cat audit/YYYY-MM-DD*.yaml`); do not load a year. **The audit is the source
for the report, not the other way round:** "the audit entry was written" is
proven by reading the new entry in the file, not by a command that returned
success. The audit proves that a write happened, not that the content is
correct; read the target for that.

**Logs must not contain secrets** ("key rotated" and the date, never the
value). A wrong entry is not edited: add a correcting one.
