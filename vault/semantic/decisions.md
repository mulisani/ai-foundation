---
name: Decision register
description: Decisions that have been made, appended in order; check before reopening a matter
type: semantic
importance: 1.0
decay_after: never
topics: [decisions]
---

# Decision register

Append new decisions at the end. A decision is not edited; a later entry
replaces it and says so. Reopening a decision needs new evidence.

Entry format:

```
## <YYYY-MM-DD> <short title>
- Decision: <what was decided>
- Decided by: <who>
- Reason: <why>
- Replaces: <earlier entry, or none>
```
