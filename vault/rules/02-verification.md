---
name: Verification discipline
description: A claim without evidence is not done: reporting, review, definition of done, report format
type: procedural
importance: 0.95
decay_after: never
topics: [verification, evidence, review, tests]
---

# Verification discipline

## 1. Core rule

**A claim without evidence is not done.**

Every claim of success, deletion or cleanup needs attached evidence that proves
**that very claim**:

| Claim | Required evidence |
|---|---|
| "The install succeeded" / "The tests pass" | the output, not the command or "tests were run" |
| "The file was deleted" | a listing or search that does not find it |
| "The service started" | the health check's answer, not the existence of the process |
| "The audit entry was written" | the line in the audit file, parsed correctly |

**A process starting is not a function succeeding**, and a request that
returned an error code means the service does not work, even though it
answered.

**Never say without evidence:** "should work now", "I changed the file", "I
removed the message", "all good". If you have no evidence, write `UNVERIFIED`
and say how to verify.

## 2. Rules for the reporter

1. **Evidence is attached to the report.** Command and output, file and lines,
   audit excerpt.
2. **Verification covers the outcome, not only the status code:** read the log
   too; a contradicting line overturns "everything works".
3. **The failure path is proven by forcing the main path to fail:** a fallback
   is untested until the main path was broken on purpose and the fallback seen
   to work.
4. **Fix the pattern, not the line:** search for every occurrence of the same
   variable or pattern. Check a deletion claim just before the report.
5. **Verification does not pollute live channels.** Use dummy targets, or
   clean up at once and show the cleanup.
6. **After a cross-cutting change, search for the bypasses:** when a change
   touches a shared layer (client, authentication, headers, error handling),
   search for code that bypasses it, then run the coded path once for real.
7. **A negative claim needs double checking:** the right path and a
   case-insensitive search before you change anything based on it.
8. **Independent recount.** Compute a deterministic result again another way
   (another tool, language or direction); two counts made the same way are not
   verification.
9. **Dates and times are measured, not guessed**, including a file's
    modification time.

## 3. Rules for the reviewer

1. **Safety-critical code is reviewed from source, not from the report**: locks,
   gates, emergency stops, budget and HALT logic always; other code by risk.
   See [00-safety.md](00-safety.md).
2. **A happy-path-only test does not prove structure.** Ask for several
   fixtures and for evidence of a deliberate failure.
3. **Test blind spots are the default.** Agents test what the task touched; ask
   separately: **which path did not run?**
4. **Confirm from the canonical source**, not a packaged copy, an old checkout
   or your own notes.

## 4. Definition of done

Work is done when **all** of these are true: the requested thing was done, not less and not more; the verification command
and its result are attached; documentation is updated if a public interface
changed; the audit entry is written; no artifacts are left (scratch files,
temporary directories, duplicates); nothing was changed that was not requested;
and it has been reported, if reporting belongs to the role.

## 5. Report format (mechanical)

```
OUTCOME: done | failed | partial | blocked
DID: <what you changed, file paths>
VERIFIED-BY: <the command or test you ran, or UNVERIFIED>
NEXT-OR-BLOCKED: <the next step, or what you need>
```

A freer report is allowed, but **never without** the `VERIFIED-BY` line.

**Report a failure verbatim.** Attach the real error text; do not summarize it
as "something went wrong". A summarized error cannot be fixed.

## 6. The silent failure trap

A system can "work" and do nothing: the report was never written, it went to
the wrong place, or it was appended to the wrong target. The checks: the report
is always the last step; the channel direction is checked before writing; after
an append, a search confirms the new heading at the **start of a line**; the
audit timestamp is read from the clock.

## 7. Metrics that are not evidence

A line count says nothing about coverage; "N/N matched" is weak when both counts
used the same method; "tests were run", "the fix works" and "the process
started" do not say the result, or that it holds now.
