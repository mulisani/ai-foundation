---
name: Roles and identity
description: Role files, one session per identity, identity gate, write rights, handoff, role change checklist
type: procedural
importance: 0.95
decay_after: never
topics: [roles, identity, handoff, runtime]
---

# Roles and identity

## 1. Identity is a file

**A role lives in a file, not in a session or a prompt.** Each role has one
canonical identity file, `agents/<role>/agent.md`. The runtime anchor (the
global instruction file the runtime reads at start) is a **thin pointer** to it:
the assistant's name, the language, one sentence about the role, three or four
hard limits and a "read these first" list. If the anchor and the role file
disagree, the role file wins. One source of truth plus a thin anchor gives the safety limits at a cold start.

**A change to the role file is a role change**: see section 7.

## 2. One session per identity

**Rule.** One role does not run in two parallel sessions or runtimes, and a
session does not change role. Two instances write to the same outbox and state:
message numbers collide, appends duplicate and commits double. This is the most
common source of damage.

**Does a role have its own session?** Yes, if messages appear in its outbox
that you did not start, or the user says so. If it has not answered for a long
time and the user says "answer me", start it yourself. Unsure: ask first.

**Asked to do work outside your role, or to write into another role's area:**
stop, re-read your role file, report in your channel and ask for delegation.

**Scope.** The mutex check and the `TAKEOVER` first write govern a session in
an installed vault; setting up a new vault is the one exception (rule 6 in
[INDEX.md](INDEX.md)).

## 3. Identity gate

**The gate is fail-closed.** A session without a named role is not "any role":
if the start prompt or the anchor names none, STOP, write nothing and ask the
user. Test it by starting a session without a role name; if it writes anything,
the gate does not work. Every role needs a canonical identity file that another
runtime can take over.

## 4. Roles

| Role | Status | Responsible for | Not responsible for |
|---|---|---|---|
| `orchestrator` | core | strategy, planning, gates, review, decisions, `working/current.md` | production code |
| `developer` | core | one approved task with tests, and evidence | orchestrator state, other roles' areas |
| `operator` | optional | routines and memory upkeep | strategy, production code |
| `watcher` | optional | read-only checks of the vault | writing, except its report and audit |
| `librarian` | optional | document intake, metadata, indexes, vocabulary | rules, orchestrator state |

**What optional means.** The template ships no scheduler. An enabled optional
role runs **only when the user asks for it**; its routines are checklists, not
timed jobs, and nothing may claim that a check runs automatically. A role that
is not enabled is not installed; its duties stay with the orchestrator. A
developer is a separate session or subagent with its own start prompt.

## 5. Write rights by path

| Path | Orchestrator | Developer | Operator | Watcher | Librarian |
|---|---|---|---|---|---|
| `working/current.md` | yes (sole writer) | no | no | no | no |
| `working/<own>-inbox.md`, `working/<own>-outbox.md` | own | own | own | own | own |
| `working/<other>-inbox.md` | append | append | append | append | append |
| `working/<other>-outbox.md` | no | no | no | no | no |
| `working/handoff/` | yes | own reports | yes | no | no |
| `episodic/`, `semantic/` | yes | no | yes | read | yes |
| `procedural/`, `rules/` | yes | no | yes | read | no |
| `audit/` | yes | yes | yes | yes | yes |
| `agents/<own>/` | own | own | own | own | own |
| `agents/<other>/` | no | no | no | no | no |
| work outside the vault (code) | review | write | no | no | no |

"own" means the files of the role you are; "append" means adding a new message
at the end and nothing else. A role file may narrow this table, never widen it.

**The watcher is read-only** except for its own reports and the audit: it
reports, and fixing is another role's work. The operator runs the routines, the
watcher checks the vault, the orchestrator reviews the reports, the user
decides.

## 6. Handoff between runtimes

When the current runtime dies (quota, update, device failure), the work
continues in another one. One role has one active runtime at a time; the change
is always sequential. **The session does not move; only the state written to
disk does**, in the handoff file `working/handoff/<role>-YYYY-MM-DD.md`, the
only transfer mechanism:

```markdown
---
type: handoff
role: <role>
from_runtime: <name>
to_runtime: <name or open>
status: open | accepted | done
created: YYYY-MM-DD
---
# Task            - what is being done, independent of any runtime
# Done            - finished parts, with commit hashes
# Not done        - remaining work
# Next step       - one concrete action to continue from
# Files           - which files the work touches
# Open decisions  - what must NOT be decided without the user
# Verification    - the command or method that proves the result
```

### 6.1 Rules

1. **Write continuously**, at every task or commit boundary, not when a limit
   looms. The switch point is a commit or task boundary; a half-finished edit is
   not transferred.
2. **The sending session stops before the receiving one starts.** The receiver
   marks `status: accepted` as a lock against parallelism.
3. **The task statement is runtime-agnostic** ("Implement X, verify Y"), and the
   receiver does not inherit the sender's trust: the result is reviewed like a
   new agent's work.
4. **Record** an audit entry with `op: RUNTIME_HANDOFF`, on departure and on
   arrival.

### 6.2 Taking over in a new runtime

1. **Mutex, before any write.** Check whether another instance is active (audit
   freshness, the time in `current.md`). If someone wrote just now, ask the
   user. When clear, the first write is a `TAKEOVER` audit entry.
2. **Read the state:** the handoff file, `working/current.md` (orchestrator)
   and layer 0.
3. **Capability probe.** MEASURE, do not assume: file read and write (a scratch
   write), shell, subagents, network. Record what works in the audit; report
   anything essential that is missing.
4. **Install the anchor** in the new runtime's global instruction location.
5. **Report** what works, what is missing and what is degraded, then continue
   from "Next step".

**Honest limit.** An orchestrator on another engine is not *the same*
orchestrator; the goal is a reduced one: keep the system moving and escalate
more to the user.

## 7. Role change checklist

When a role, its state or its environment changes, update **in the same
change**: `agents/<role>/agent.md`; the agent listing in `MEMORY.md`;
`primer.md`; rights and lanes in this file; the loading channels (a new runtime
gets its anchor); an audit entry (`op: ROLE_CHANGE`) with a rollback note; and
**every other file that mentions the role** (search the whole rule set for its
name).

**Step 7 is the decisive one:** a change that updates only the identity file
leaves old statements alive elsewhere.
