---
name: Coding and release standard
description: Clear code fixable without AI, language, environment independence, packaging, public/private line
type: procedural
importance: 0.95
decay_after: never
topics: [coding, quality, packaging, release, localization, configuration]
---

# Coding and release standard

## 1. Language of code and documentation

- **Code and technical documentation are in English by default:** names,
  comments, docstrings, tests, commit messages, `README.md` and command-line or
  API instructions. If the user prefers another language, record that choice
  here.
- **Interface and user messages (i18n):** interface texts and end-user messages
  live in language files (default `en`), not hard-coded inside the logic.
- **The vault and the conversation** follow `{{WORKING_LANGUAGE}}`.
- **Existing code in another language** is moved over module by module; the
  standard applies to new code at once, unless the task file states an
  exception.

## 2. Environment independence

**Never in code, tests or example configuration:** user-specific absolute
paths, fixed host names, IP addresses or private network addresses, or names of
people or personal agents hard-coded into application logic. **Configuration is
resolved in this order:** an environment variable; the user's local
configuration file (per-user, or git-ignored); a platform default data
directory, or a lookup on `PATH`.

## 3. Installable packaging and release

When the code is meant to be released:

- **Package structure:** the project defines itself as an installable package
  with entry-point commands.
- **Required release files:**
  - `README.md`: what it is, requirements, installation on a clean machine,
    setup, testing
  - `LICENSE`
  - example configuration and example environment files, with safe sample
    values only
  - an `init` command or setup script that creates the per-user settings on
    first run
- **Runtime data** (profiles, sessions, models, caches, databases) goes into the
  application's data directory, never into version control.
- **Clean-environment install test (done-criterion):** the package is not done
  until an automated test has installed it into an empty environment outside
  the repository with a temporary home directory, run `init`, started the
  application and verified that the main page and static files respond; tests
  inside the repository find the files in the source tree and are not enough.
- **Personal terms in cleanliness tests:** names, user names and host names are
  never written into tests, not even split up; read them from a git-ignored
  local file or an environment variable, and skip the test when the list is
  absent.

## 4. The line between public and private

- **Public:** general application code, tests, translation files, service unit
  templates and documentation.
- **Private:** the personal vault and its memory, device profiles, personal
  context add-ons and local settings.
- **History:** a private repository with personal paths, names or memory in its
  history is not made public directly; release a cleaned new repository or a
  clean export.

## 5. Clear code that can be fixed without AI

- **A person understands it at first glance.** A simple, direct solution always
  beats clever meta-code.
- **Small, unambiguous functions** around one task, with shallow nesting and
  clear return paths. No abstraction or layer that has only one user.
- **No hidden logic:** no dynamic import tricks, silently swallowed exceptions or
  hidden global state. An error message says what went wrong and how to check it.
- **Clear names and why-comments.** Public functions and classes have a short
  docstring; comments explain the non-obvious *why*.
- **Fixable without AI.** Structure, start-up and troubleshooting are documented
  (`README.md`, `docs/`) well enough that a person can find the file, follow the
  data flow and fix it without knowing this whole system.

## 6. Scope discipline

- Do not add features that were not requested.
- Do not refactor code unless asked.
- Do not add comments or docstrings to code you did not change.
- Security first: no command injection, path traversal or secrets in source or
  logs.

Tests are run and their output is attached before "done"
([02-verification.md](02-verification.md)).
