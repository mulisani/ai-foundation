---
name: <Loop name> tasks
description: Task file of one autonomous loop - tasks, gates, budget and log
type: working
importance: 0.7
decay_after: never
created: <YYYY-MM-DD>
topics: [loop, tasks]
status: TEMPLATE
---

# Loop: <name>

Copy to `working/loops/<name>-tasks.md`. Set `status: active` only after the
user has approved the plan and started the loop.

**Budget:** at most <N> iterations and <duration>.
**HALT:** read `working/HALT` before every iteration.
**Approved by:** <user>, <date>

## Task 1: <title>

**Goal:** <one sentence>
**Files:** <paths>
**Verification command:** `<command>`
**Done when:** <criterion>
**Status:** todo

## SUGGESTIONS

New ideas and findings go here. They are not implemented.

## LOG

- <date time> <task> <outcome and evidence>
