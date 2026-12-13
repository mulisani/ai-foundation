# Memory parity: what instructions achieve and what needs a mechanism

Question: if a new user installs only the vault, does their memory work like
the memory of a mature setup built on the same practices?

**Short answer:** the structure and the discipline transfer. The guarantees do
not. With instructions alone every mechanism below is something the agent is
asked to do; in a mature setup several of them happen whether the agent
remembers or not.

Gap levels: **none** (instructions are enough), **partial** (works while the
agent follows the rule; failures stay unnoticed or are noticed late),
**large** (instructions cannot provide it).

This analysis was made by reading the rules, role files, scripts and hooks of
one mature setup. It is a design comparison, not a measurement: how often an
agent actually follows each rule with instructions alone is `UNVERIFIED`. To
check it, run the installed vault for some weeks, then count the findings of
`vault_check.py` and the writes that have no audit entry.

## Mechanisms

| Mechanism | How a mature setup implements it | What instructions alone achieve | Gap | Remedy |
|---|---|---|---|---|
| Start-of-session reading (primer, layer 0) | the software that builds the prompt inserts layer 0 and the state file; a start hook does the same | the anchor file tells the agent to read them; usually done | partial | rule text; hook |
| Rules surviving context compaction | a hook re-inserts a layer 0 reminder after compaction; long chats are summarized by a program that keeps the rules in the prompt | "read layer 0 again" is itself a rule that can be summarized away | large | hook; where the runtime has none, not portable |
| State file is state, not a log | the file is inserted into every prompt, so bloat is noticed; size and age are checked | a written rule; the file tends to grow | partial | rule text; hook shows it each session |
| Append discipline | scripts that lock the file while appending | careful editing and self-checks after each write | partial | extras script (audit entries); git |
| Audit trail | an append script: locked append, time from the clock, mandatory keys, extra gates on quotations and evidence labels | entries by hand; keys, times or whole entries get lost | partial | extras script. Nothing here detects a write that has no entry |
| Index generation and staleness | indexes generated from frontmatter, with a check that fails when stale | hand-edited indexes drift | partial | extras script |
| Search | a local hybrid index: keywords plus embeddings, link-graph expansion, weighting by importance and freshness, a measured quality benchmark | the runtime's file search; exact words only | partial in a small vault, large in a big one | extras script (BM25, optional re-ranking); graph, weighting and benchmark are not included |
| Importance, decay, consolidation | a scanner classifies files by age and importance; a librarian role proposes metadata with a local model; a read log supports disuse decay | the thresholds are written down; consolidation happens when someone asks | partial; large for disuse decay | rule text; a calendar reminder. No scanner or read log is included |
| Channel rotation and shrink guard | a rotation script that locks, archives and verifies; a guard that compares files with their history | manual rotation; truncation can go unseen | partial | extras script (`vault_check.py` history check); rotation stays manual |
| Identity lock (mutex) | a lock owned by the server that runs the sessions | the agent looks for signs of another session; two can start at once | large | not portable: it needs one program that all sessions go through |
| HALT | the program that starts runs checks the file; tools and loops refuse to run | the agent checks at start and between steps | partial | hook (blocks tool calls) |
| Verification of claims | verify scripts, mechanical gates in loops, a second model or person reviewing | rule text with a strict report format; the agent judges its own work | partial | rule text; the user asks for evidence; a task-specific gate command |
| Night watch (watcher) | a scheduled read-only role that reports each morning | the check runs when the user asks | large for unattended checking | scheduler running `vault_check.py`; injection and contradiction review still needs an agent |
| Git as backup and guard | the vault is a repository with routine commits and an off-machine copy; git hooks protect branches | the agent can be asked to commit | partial | rule text; scheduler. An off-machine copy is the user's decision |

## Conclusion by level

### (a) Instructions alone

**Brings:** the layer model, the memory directories, frontmatter, the save
threshold, append and audit habits, verification and reporting discipline, role
boundaries, lesson capture. For one user with one session at a time and a small
vault this is expected to give most of the daily value (`UNVERIFIED`).

**Missing:** any guarantee. Rules can fade after compaction, indexes drift,
audit entries are skipped, nothing runs while nobody is looking.

### (b) Plus the extras scripts

**Brings:** well-formed audit entries with real timestamps, indexes that can be
regenerated and checked, detection of broken links and lost history, ranked
search.

**Missing:** the agent still has to choose to run them. Missing audit entries
are not detected.

### (c) Plus hooks

**Brings:** layer 0 and the current state return at start and after compaction
without the agent's cooperation; HALT blocks tool calls.

**Missing:** hooks differ between runtimes, and some have none for compaction.
No mutex, no enforcement of append or audit, no unattended work.

### (d) Plus a local model

**Brings:** search that ranks by meaning as well as words, with vault text
staying on the machine. A local model could also draft summaries and metadata
for the user to approve; no example for that is included.

**Missing:** the example only re-ranks keyword hits. Full semantic indexing,
graph expansion, a quality benchmark, automatic consolidation, a session
server with locking, context compaction under your own control and unattended
roles all need software that this template does not ship.

## Recommendation

Start at (a). Add the scripts and the check once the vault holds real memory.
Add the hook as soon as a long session has forgotten a rule. Add the model only
when keyword search misses things you know are there.
