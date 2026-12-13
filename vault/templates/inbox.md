---
name: <Role> inbox
description: Messages to the <role> role; append at the end, read from the end
type: working
importance: 0.5
decay_after: never
topics: [communication, inbox]
---

# <Role> inbox

Append only. The newest message is the last one. The message number is the
current maximum plus one. After reading a message you cannot finish yet,
append a `**[READ] Message N, <date> <time>**` marker with its state.

## Message <N>: <title>

**From:** <role>
**Date:** <YYYY-MM-DD>
**Time:** <HH:MM:SS>
**Type:** <Task | Question | Information>
**Priority:** <NORMAL | HIGH | THANKS>

<expected result, limits, definition of done>

---

*<role>, <YYYY-MM-DD HH:MM:SS>*
