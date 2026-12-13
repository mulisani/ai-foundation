---
name: File operations
description: Append discipline and methods, line endings, paths, confirmation commands, write boundaries
type: procedural
importance: 0.95
decay_after: never
topics: [files, append, write discipline, shell]
---

# File operations

## 1. Append is the default, overwrite is the exception

### 1.1 What append-only means

| File | Kind | Write |
|---|---|---|
| `working/<role>-inbox.md`, `working/<role>-outbox.md` | channel | append only |
| `audit/YYYY-MM-DD.yaml` | log | append only |
| `MEMORY.md`, `topics/index.md` | index | append or targeted edit |
| `procedural/*.md`, `rules/*.md` | rule | targeted edit |
| `episodic/*.md`, `semantic/**/*.md` | new memory file | create; a new file may be written in one go |

**Writing a new memory file in one write is correct**: the file is new and has
no history. **Updating an index** is an append or a targeted edit.

### 1.2 Why, and what never

A whole-file write replaces the file silently, with no diff: writing 10 kB over
a 100 kB file "succeeds" and destroys the history. If size, lines or headings
shrink after a write, history was lost.

**Never** write a whole file, or use an unanchored search-replace, on a channel
file, the audit file, `MEMORY.md` or `topics/index.md`. The one exception is
channel rotation ([03-communication.md](03-communication.md) section 7).

## 2. Two ways to append

Use an **edit anchored on the last line** for short content when a unique
anchor line exists (the last message's signature); use a **staging file** for
long content, content with quotes or special characters, or an uncertain anchor.

### 2.1 Edit anchored on the last line: the default

Read the end of the file (not all of it), use the last message's signature line
as the anchor, and apply the replacement (anchor, blank line, new content) in
one call. Success: the file grew by exactly the new content and the number of
`## Message` headings grew by one. Failure: the anchor was not found or the file
changed since you read it (read the end and anchor again), or the new heading is
not at the start of a line (a newline is missing; fix it with one edit).

### 2.2 Staging file, then append

1. Write the new content to a **temporary** file, never to the channel file.
2. Preflight: the message number is free, the heading does not exist in the
   target, and both the target and the staged content end with a newline.
3. Append: `cat <stage> >> <target>`
4. Postflight: the target grew by exactly the staged size, the line count and
   the heading count grew (the latter by one), and the new heading is found
   exactly once at the start of a line.
5. Remove the staged file.

Without a shell, use the anchored edit (on the last lines if no unique anchor
exists).

## 3. Line endings are measured, not assumed

Before appending, check which line ending the target uses (for example, count
lines that end with a carriage return) and match it. If the measures change
drastically after an append, **stop and report**; do not repeat the write.

## 4. Paths

- Use absolute paths, in the form the program opening the file expects;
  translate paths from other documents to your environment.
- **Version history.** Keep the vault in its own private git repository, so that
  an old version of a file can be restored. The append discipline still holds:
  it protects against write errors, not only sync conflicts.

## 5. Confirmation commands (after every write)

```bash
wc -c <file>                      # size: after >= before
wc -l <file>                      # lines
grep -cE "^## Message " <file>    # headings in a channel
grep -nE "^## Message N:" <file>  # the new heading starts a line
stat -c '%y' <file>               # modification time, measured
```

For an audit file, see [05-audit.md](05-audit.md) section 5.2. **If a check
fails, report it at once**; do not "fix it later".

## 6. Newline at the end of the file

**Appended content must start and end with a newline.** Otherwise the heading
sticks to the previous line and every line-anchored parser misses the message.

## 7. Write boundaries

Never overwrite another role's memory file, write into another role's outbox,
change messages in another role's inbox (appending a new one is how you send
it), edit or delete audit entries, or ignore HALT; only the orchestrator edits
`working/current.md`. Every write gets an audit entry.
