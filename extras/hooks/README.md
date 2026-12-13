# Hooks (optional)

A hook is a command that the agent runtime runs by itself. It does not depend
on the agent remembering a rule, which is the point.

## What the example does

[claude-code-settings.example.json](claude-code-settings.example.json):

- `SessionStart` (`startup`, `resume`, `compact`) prints layer 0 and
  `working/current.md` into the context, or a stop notice if `working/HALT`
  exists.
- `PreToolUse` (all tools) blocks the tool call while `working/HALT` exists.

## Install (Claude Code)

1. Read the two commands. A hook runs without asking, so install only what you
   understand.
2. Replace `{{VAULT_PATH}}` with the absolute path of your vault.
3. Merge the `hooks` object into `~/.claude/settings.json` (all projects) or
   `.claude/settings.json` (one project). Keep the hooks you already have.
4. Test it: start a session and ask which hard rules it was given. Then create
   `working/HALT`, ask for any file read, see that it is blocked, and delete
   the file yourself.

Limits: while HALT exists the agent cannot use tools, so it cannot remove the
file; HALT stops only the tool calls of runtimes that load this hook; very long
hook output is cut (reported limit 10,000 characters, `UNVERIFIED`), so keep
`current.md` short; the commands need a POSIX shell.

## Other runtimes

Gemini CLI has `SessionStart` (JSON output with
`hookSpecificOutput.additionalContext`) and `BeforeTool` (exit code 2 blocks),
but no re-run after compression. For Codex CLI and others the hook facts are
`UNVERIFIED`; the facts here, and the Claude Code points about plain output and
exit code 2, come from summaries of vendor documentation, so the test in step 4
is what verifies them for your installation.

Where there is no usable hook, keep the rule text: the anchor file names what
to read, and the primer says to read layer 0 again after a compaction.
