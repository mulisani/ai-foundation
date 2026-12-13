---
name: <Role> outbox
description: Reports from the <role> role; append at the end, read from the end
type: working
importance: 0.5
decay_after: never
topics: [communication, outbox]
---

# <Role> outbox

Append only. The newest message is the last one. Read the current maximum
message number just before writing.

## Message <N>: <title>

**From:** <role>
**Date:** <YYYY-MM-DD>
**Time:** <HH:MM:SS>
**Type:** Information
**Priority:** NORMAL

**Done:** <summary>

**Written to:** <paths>

**Evidence:** <command and result>

**Open:** <what remains, if anything>

---

*<role>, <YYYY-MM-DD HH:MM:SS>*
