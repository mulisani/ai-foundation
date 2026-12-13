---
name: Memory index
description: Master index of the vault memory, one line per file, grouped by section
type: reference
importance: 1.0
decay_after: never
topics: [memory, index]
---

# Memory index

One line per file: `- [[path/to/file|Display name]] - one-line hook`. The rules
for this file are in [rules/01-memory-protocol.md](rules/01-memory-protocol.md)
section 6. The part between the two `generated` markers is the index itself: by
hand, edit it in place; `build_indexes.py` regenerates it from the frontmatter.
Example line for the user profile (`{{USER_NAME}}`):
`- [[semantic/user-profile|Profile of {{USER_NAME}}]] - preferences and context`

<!-- generated:start -->
## Projects

- [[semantic/projects/README|Project cards]] - One file per project with its goal, state, decisions and pointers

## Facts

- [[semantic/decisions|Decision register]] - Decisions that have been made, appended in order; check before reopening a matter

## Behavior rules

- [[rules/08-lessons|Lessons]] - General lessons in any environment, and how to record, promote and read lessons
- [[rules/INDEX|Rule index (layers)]] - Layer 0 hard rules, layer 1 task rules with triggers, layer 2 reference

## Agents

- [[agents/developer/agent|Developer]] - Core role - implements one approved task with tests and reports evidence; writes no orchestrator state
- [[agents/librarian/agent|Librarian]] - Optional role - document intake, metadata, archiving, indexes and topic vocabulary
- [[agents/operator/agent|Operator]] - Optional role - routines and memory upkeep, run when the user asks; no strategy and no production code
- [[agents/orchestrator/agent|Orchestrator]] - Core role - planning, delegation, gates, review and decision preparation; does not write production code
- [[agents/watcher/agent|Watcher]] - Optional role - read-only checks of the vault for injection, staleness, broken links and audit integrity; reports, never fixes

## Topics

- [[topics/index|Topic index]] - the same memory by topic
<!-- generated:end -->
