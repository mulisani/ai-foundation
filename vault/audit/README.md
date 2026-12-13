---
name: Audit log
description: One append-only YAML file per day recording every write
type: reference
importance: 0.9
decay_after: never
topics: [audit]
---

# Audit log

One file per day, `<YYYY-MM-DD>.yaml`. Append one entry for every write, using
[templates/audit-entry.yaml](../templates/audit-entry.yaml). Never edit or
delete an entry. Details: [rules/05-audit.md](../rules/05-audit.md).
