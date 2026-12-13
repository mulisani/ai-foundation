# Extras (optional)

The vault works with instructions alone; these examples add mechanisms for what
an instruction cannot guarantee. Nothing here is installed by default. The
analysis is in `docs/memory-parity.md` in the source repository of AI
Foundation; it is not installed with the vault.

| File | What it does (and the gap it covers) |
|---|---|
| `scripts/audit_append.py` | appends one audit entry with clock time, mandatory keys and a locked append (malformed entries, guessed times) |
| `scripts/build_indexes.py` | generates `MEMORY.md` and `topics/index.md` from frontmatter; `--check` detects stale ones (drifting indexes) |
| `scripts/vault_check.py` | checks frontmatter, links, indexes, placeholders and lost history in append-only files (silent decay) |
| `search/vault_search.py` | ranked keyword search, optional re-ranking with a local embedding model |
| `hooks/` | puts layer 0 and the state back into context; blocks tools on HALT (rules lost in compaction) |

## Install

Opt in file by file. Copy `scripts/` and `search/` to a directory outside the
vault, keeping `build_indexes.py` and `vault_check.py` together (the second
imports the first). Python 3.10 or newer, standard library only;
`audit_append.py` needs a POSIX system and the history check needs `git`. Set
`VAULT_PATH` or pass the vault path, and set `VAULT_TIMEZONE` to your IANA
timezone (the `{{TIMEZONE}}` answer) or pass `--timezone`; otherwise the system
zone is used, which may differ from the one `rules/05-audit.md` requires.

```sh
export VAULT_TIMEZONE="{{TIMEZONE}}"
python3 scripts/audit_append.py --vault "{{VAULT_PATH}}" --agent orchestrator \
    --op MEMORY_WRITE --target semantic/example.md --target topics/index.md \
    --reason "<why>" --evidence "<command and result>"
python3 scripts/build_indexes.py "{{VAULT_PATH}}"
python3 scripts/vault_check.py "{{VAULT_PATH}}"
python3 search/vault_search.py --vault "{{VAULT_PATH}}" --no-embed "<words>"
```

`--target` can be repeated to record several paths in one entry.

`build_indexes.py` writes only between the two marker comments that the shipped
`MEMORY.md` and `topics/index.md` already contain, so the first run duplicates
nothing; it lists every non-empty section, also one with a single file.
`vault_check.py` compares append-only files with the git history, so that part
needs a git repository (protocol step 7); without git it prints one note and
skips only that comparison.

Rotating a channel file shrinks it on purpose. Pass
`--allow-shrink working/<role>-inbox.md` to `vault_check.py` until the rotation
is committed.

## Local embedding model

`vault_search.py` can ask a local model server to re-rank the keyword hits: by
default an [Ollama](https://ollama.com) server on this machine with the public
model `bge-m3` (`ollama pull bge-m3`); change it with `--url` and `--model` (or
`EMBED_URL`, `EMBED_MODEL`). Without a server the search still works. A server
on another machine would receive your vault text, so it needs `--allow-remote`.

## Scheduling

Only the check is worth scheduling; it reads and never writes. For example, a
daily cron line (`<extras>` is the directory you copied the files to):

```
0 7 * * * python3 <extras>/scripts/vault_check.py "{{VAULT_PATH}}" > "$HOME/vault-check.log" 2>&1
```

A check that nobody reads does nothing: make reading it part of the session
start.
