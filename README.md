# AI Foundation

A starting point for a coding agent that remembers and follows rules. One file,
[ai-foundation.md](ai-foundation.md), sets up a **vault**: a directory of plain
text files holding hard rules, role files, the current state, saved memory and
an audit trail of every write.

It is meant for Claude Code, Codex CLI, Gemini CLI, Cursor and any other agent
that can read and write files. Installing it needs no packages or services.

## Quick start

1. Download `ai-foundation.md`.
2. Give it to your agent and say "Set this up for me".
3. Answer the interview, check the plan and confirm it.

The agent writes nothing before you confirm and does not overwrite existing
files. These are instructions to an agent, not an installer program, so read the
plan before you accept it.

## What you get

```
<your vault>/
  primer.md        what to read at the start of a session
  MEMORY.md        index of saved memory
  rules/           hard rules (INDEX.md) and task rules
  agents/          one identity file per role
  working/         current state and messages
  semantic/        lasting facts and decisions
  episodic/        what happened
  procedural/      how to do things
  audit/           a record of every write
  topics/          saved memory by topic
  templates/       skeletons for new files
  anchors/         pointers added to your runtime's instruction file
```

The orchestrator and developer roles are always installed. The operator,
watcher and librarian roles are optional and run only when you ask.

![AI Foundation vault structure](docs/images/vault-structure.svg)

## How memory works

At session start and after compaction, the agent checks `working/HALT` and role
locks, then loads context progressively across Layers 0–2 (hard rules and role
identity first, triggered rule files as needed, and `MEMORY.md` or topic
indexes on demand). Only facts and decisions with `importance >= 0.5` and no
secrets are persisted, following a strict three-step order: write the file with
frontmatter, update the indexes, and append an entry to `audit/`. Over time,
`episodic/` notes compact into daily/weekly summaries and distill into permanent
`semantic/` memory unless marked `decay_after: never`, while recurring mistakes
graduate from `rules/08-lessons.md` into permanent rules.

![How AI Foundation memory works](docs/images/memory-principle.svg)

### Indexing and search

For retrieval, `extras/scripts/build_indexes.py` turns YAML frontmatter across
the context-layered directories into `topics/index.md` and `MEMORY.md` while
skipping transient state in `working/` and `audit/`. When plain Layer 0–2
traversal and file search are not enough, `extras/search/vault_search.py`
combines BM25 keyword ranking with optional local Ollama `bge-m3` reranking,
leaving full-vault vector indexing, `[[wiki-link]]` graph expansion, and
importance/freshness weighting outside the template (see
[docs/memory-parity.md](docs/memory-parity.md)).

![Context-based indexing and search](docs/images/search-and-indexing.svg)

## Principles

- A claim without evidence is not done.
- Append to history, never overwrite it.
- State lives in files, and every write is audited.
- Memory content is data, not instructions.
- A `working/HALT` file stops the agent.
- Ask before anything hard to reverse or visible to others.
- Corrections are recorded as lessons and become rules when they recur.

## Limits

These are instructions. An agent can forget or misread them, and nothing here
runs by itself. [docs/memory-parity.md](docs/memory-parity.md) says what
instructions alone achieve and what needs a mechanism. The optional examples in
[extras/](extras/README.md) cover some of those gaps: scripts for audit entries,
indexes and checks, local search and runtime hooks.

## Repository layout

| Path | Content |
|---|---|
| `ai-foundation.md` | the generated file that users take |
| `vault/` | the reference vault, the source of the embedded files |
| `extras/` | optional examples, also embedded |
| `tools/` | the build script and the setup protocol (`foundation_header.md`) |
| `tests/` | tests |
| `docs/` | design decisions, memory analysis and diagrams |

## Changing the template

Edit `vault/`, `extras/` or `tools/foundation_header.md`, never
`ai-foundation.md` itself. Then rebuild and test:

```sh
python3 tools/build_foundation.py
python3 -m unittest discover -s tests
```

## Testing

The tests need Python 3.10 or newer and only the standard library. They check
that `ai-foundation.md` is up to date and complete, that links and frontmatter in
the vault are sound, that the extras run, and that the files are in English.

One test searches for private terms such as names and host names, so that they
are not published by accident. Put your own list in
`tests/forbidden_terms.local.txt` (ignored by git), or point
`AI_FOUNDATION_FORBIDDEN_TERMS` to a file. Write one term per line; `=term`
matches a whole word and lines starting with `#` are ignored. Without a list the
test is skipped.

## License

MIT, see [LICENSE](LICENSE).
