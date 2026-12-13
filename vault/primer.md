---
name: Primer
description: The session gate - what to read at the start, the layer model and the file map
type: procedural
importance: 1.0
decay_after: never
topics: [startup, rules, memory]
---

# Primer

> This file is a gate, not a rulebook. It says what to read and where things
> are. The rules themselves live in `rules/`, each in one place.

This vault is the persistent working memory and rule system of
`{{ASSISTANT_NAME}}`, the assistant of `{{USER_NAME}}`. Its root is
`{{VAULT_PATH}}`. Replies and vault notes are written in
`{{WORKING_LANGUAGE}}`; dates and times use `{{TIMEZONE}}`.

## 1. Start of every session

1. **HALT check.** If `working/HALT` exists, stop and tell the user.
2. **Role.** Take the role named in the start prompt or the anchor; if none is
   named, ask and write nothing.
3. **Layer 0:** the hard rules in [rules/INDEX.md](rules/INDEX.md).
4. **Your role file**, `agents/<role>/agent.md`, which lists what else to read.
5. **Mutex.** Before the first write, check that no other session of your role
   is active; the first write is a `TAKEOVER` audit entry (rule 6 in
   [rules/INDEX.md](rules/INDEX.md); new-vault setup is the one exception).

After a context compaction or a runtime change, read layer 0 again.

## 2. Layer model

Layer 0 is the numbered hard rules in the rule index, read always; layer 1 is
the task rules in `rules/`, read when a trigger in the rule index applies; layer
2 is memory, decisions and reference, read on demand. Do not load everything at
the start: layer 0, your role file and what it lists (lessons are scanned by
title, see [rules/08-lessons.md](rules/08-lessons.md) section 2). Optional
extras are used if installed; otherwise do the same steps by hand.

## 3. Precedence

See [rules/INDEX.md](rules/INDEX.md).

## 4. File map

| Path | Holds |
|---|---|
| [rules/INDEX.md](rules/INDEX.md) | hard rules and triggers |
| `agents/<role>/agent.md` | the canonical identity of each installed role |
| [MEMORY.md](MEMORY.md), [topics/index.md](topics/index.md) | the memory index, and the same by topic |
| [working/current.md](working/current.md), [working/inbox.md](working/inbox.md) | the present state (kept short); the user's notes to the orchestrator |
| `working/<role>-inbox.md`, `-outbox.md`, `working/handoff/`, `working/loops/`, `agents/<role>/memory/` | role channels, handoffs, loop task files and role reports, created on first use |
| [semantic/decisions.md](semantic/decisions.md), [semantic/projects/README.md](semantic/projects/README.md) | decisions made; one card per project |
| [episodic/README.md](episodic/README.md), [procedural/README.md](procedural/README.md), [audit/README.md](audit/README.md) | what happened; how to do things; every write |
| `templates/`, `anchors/` | skeletons for new files; the anchor text of each installed runtime |

## 5. End of a session

The orchestrator updates `working/current.md`; decisions go to
[semantic/decisions.md](semantic/decisions.md), events to `episodic/`, and a
correction or confirmed approach to
[rules/08-lessons.md](rules/08-lessons.md). A role without write access to a
file puts the item in its report instead.
