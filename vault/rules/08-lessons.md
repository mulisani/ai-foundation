---
name: Lessons
description: General lessons in any environment, and how to record, promote and read lessons
type: procedural
importance: 1.0
decay_after: never
topics: [lessons, verification, safety, process]
---

# Lessons

> A lesson is a short record of what went wrong or of an approach that was
> confirmed to work. It becomes a rule when it recurs (section 2). Lessons are
> scanned at the start of a session (see Reading below).

## 1. Lessons that hold in any environment

### L01. Existence is not causation
- **Rule:** Before claiming that X causes Y, run a with/without test. If it cannot be run, say the claim is untested.
- **Seen:** 1

### L02. An empty search result is not proof of absence
- **Rule:** State the method (what, where) and a control: something the same search would have found.
- **Seen:** 1

### L03. If success and failure print the same output, the command is not a test
- **Rule:** A check must print or return something different for success and for failure.
- **Seen:** 1

### L04. A green test built from the same assumption as the code only proves consistency
- **Rule:** Take facts from a source and name the source in the test.
- **Seen:** 1

### L05. Before reading a timeout as a product bug, prove that the target process started
- **Rule:** Check that the process exists and read its own log before interpreting the timeout.
- **Seen:** 1

### L06. Try a gate command before a loop depends on it
- **Rule:** Run it against the current state (it must fail for the expected reason), then against a small correct sample (it must pass). A gate over generated content measures the content, not only the file's existence.
- **Seen:** 1

### L07. A conditional approval for an irreversible action needs each condition confirmed separately
- **Rule:** Send the evidence for each condition, wait for the answer, then act. "Proceed if the working tree is clean" means: show the status, get the go-ahead.
- **Seen:** 1

### L08. Quote only what can be found in a source file
- **Rule:** Search the source for a quotation of more than a few words before using it. If it is not found, paraphrase and say so.
- **Seen:** 1

### L09. Label evidence by kind
- **Rule:** Start the evidence field with `RUN:` (a command), `FILE:` (a file read), `FETCH:` (an external source), `INFER:` (reasoning) or `2ND:` (an independent recount).
- **Seen:** 1

### L10. Test a safeguard with a bypass attempt, not only the direct block
- **Rule:** For each safeguard, try at least one alternative route to the same result and record what happened.
- **Seen:** 1

### L11. A prompt is not a security boundary: block secrets structurally
- **Rule:** Keep secrets where the writing tools never read, exclude them from logs by construction, and let a check (not a sentence) fail when one appears.
- **Seen:** 1

### L12. Verify that a process or session has really ended before saying so, and before starting its replacement
- **Rule:** List the processes and check the state. A pattern-based kill can also hit your own command line.
- **Seen:** 1

## 2. Recording a new lesson

**Capture.** When the user corrects your behaviour, or confirms that an
approach works, record a lesson:

```markdown
### L<NN>. <one-line title>
- **Rule:** <what to do and how to apply it; add the reason if it is not obvious>
- **Roles:** <roles the lesson applies to; omit if it applies to every role>
- **Seen:** <count> (first seen: YYYY-MM-DD)
```

Write for a reader who was not there: no names, device details or history, only
what generalizes (a lesson tied to one machine, program or person belongs in a
project note). The title is what the start-of-session scan sees, so it must say
what kind of work the lesson concerns.

**Promotion.** A lesson seen at least twice, or with importance 0.8 or higher,
becomes a permanent rule in the matching file in `rules/` (`decay_after: never`);
the lesson entry is removed and `op: LESSON_PROMOTED` is audited (see
[01-memory-protocol.md](01-memory-protocol.md) section 10). **Expiry:** a lesson
that no longer applies is removed with `op: LESSON_EXPIRED`.

**Reading.** At the start of a session, for every role, scan before you read:
list the titles (lines that start with `### L`) and the **Roles** lines, then
read in full the lessons whose title concerns the work ahead or whose **Roles**
line names your role (no **Roles** line means every role). When a trigger in
[INDEX.md](INDEX.md) points here later, search the file for the words of the
work and read what it finds.
