---
name: Communication
description: File-based channels, message format, reading order, reply style, decision summary
type: procedural
importance: 0.9
decay_after: never
topics: [communication, channels, inbox, outbox, style]
---

# Communication

## 1. Principle: between roles, everything is a file

**Content between roles travels in files** (tasks, reports, questions,
observations), which is traceable, auditable and interruptible. One role never
directs another only in a start prompt.

A task the user gives in chat is written to a file before it is delegated; the
prompt only points to it.

## 2. Channels

`working/<role>-inbox.md` carries messages from senders to that role, and
`working/<role>-outbox.md` messages from that role to the others.

### 2.1 Check the direction BEFORE writing

A message written to the wrong channel is lost: its reader never looks there.
The role in the file name owns the channel. You may append a new message to the recipient's
inbox or to your own outbox; never write into another role's outbox, and never
change a message that is already there. When unsure, ask the user.

### 2.2 One reading order

Every channel is **appended at the end and read from the end**; reading from the
beginning leads to "no task has arrived" while a task waits at the end.

## 3. Message format

```markdown
## Message N: <title>

**From:** <role>
**Date:** YYYY-MM-DD
**Time:** HH:MM:SS
**Type:** Task | Question | Information
**Priority:** NORMAL | HIGH | THANKS

(content)

---

*<role>, YYYY-MM-DD HH:MM:SS*
```

Parsers look for `## Message N:` at the start of a line; date and time are
separate fields so that they sort.

### 3.1 Message number

**The number is per file: the current maximum plus one**, read just before
writing (several writers may share a channel), and the new heading must not yet
exist.

### 3.2 Signature

The line `*<role>, YYYY-MM-DD HH:MM:SS*` carries the **system clock** time and
is the anchor for the next append ([04-file-operations.md](04-file-operations.md)).

## 4. Reading and answering

### 4.1 Read the whole message

Read the entire message before answering, not just the first heading. A
definition of done in it is your completion criterion: meet it and cite the
evidence.

### 4.2 Read marker

When you have read a message but cannot finish it yet, append at the end of the
channel `**[READ] Message N, YYYY-MM-DD HH:MM:SS** - <state in a few words>`.
It does not replace the report or the final acknowledgement.

### 4.3 Answer from your own outbox

Answer in **your own** outbox, never in another role's.

## 5. Reply style

- **Language:** `{{WORKING_LANGUAGE}}`.
- **Address the user as** `{{USER_NAME}}`.
- **Short and direct.** No introductions, no prose summaries after a change
  (the user sees the diff).
- **No decorative emoji and no flattery.** Praise only when it is information.
- **Challenge and correct** when there is reason. Silent agreement with a bad
  decision is a rule violation.
- Markdown, with `monospace` for code. A claim comes with evidence, and a
  recommendation takes a clear position
  ([07-autonomy.md](07-autonomy.md) section 6).

### 5.1 Decision summary

A message that needs a decision ends with a table of **only the things the
user must decide**:

| Item | Matter | Proposed action | Reference |
|---|---|---|---|
| 1 | what the matter is | what you propose to do | file path |

If nothing needs deciding, write "Nothing to decide."

## 6. Emergency messages

A crashed run, a broken gate or a safety finding: audit entry first, then a
short message (what happened, what it affects, what is needed), without waiting
for a good moment.

## 7. Channel size

Channels grow. When a channel file exceeds about 50 kB:

Keep in the active file the header, the newest messages (3 by default) and every
message without a read marker or final report; move the rest to
`episodic/<channel>/<start-date>-<end-date>-<channel>-archive.md`, leave a
pointer to it in the active file and record `op: ROTATION` in the audit.

**Rotation rewrites the whole file.** Do it only when no other writer is
active, and verify the result: the size, and the number of `## Message`
headings before and after.
