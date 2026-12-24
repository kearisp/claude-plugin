# Kearisp plugin for Claude Code

A personal collection of general-purpose skills and hooks for Claude Code.

## Install

```shell
claude plugin marketplace add kearisp/claude-plugin
claude plugin install kp@kearisp
```

Or from inside a session:

```
/plugin marketplace add kearisp/claude-plugin
/plugin install kp@kearisp
```

## Skills

- `/kp:changelog` — generate release notes for any repository from Conventional Commits, grouped by
  type (Breaking Changes, Features, Fixes, …). Submodule-aware: in a monorepo it works on a chosen submodule's
  own history, tags and remote. By default covers the upcoming release: from the latest tag to `HEAD`.
  The entry is proposed as an edit of `CHANGELOG.md`: accept it, or just copy the text from the diff and reject.
  Examples: `/kp:changelog v1.4.0`, `/kp:changelog packages/api v1.3.0..v1.4.0`.

- `/kp:step-plan` — describe a task in `.claude/plans/NN-topic.md` and run the skill on that file. Claude asks
  its questions one by one and builds a plan with checkboxes in the same file, then implements it step by step,
  each after your approval. A step that grows into a separate task can be moved to its own plan.
  Example: `/kp:step-plan .claude/plans/05-checkout.md`.

- `/kp:ticket-description` — turn a generic ticket title ("Updating profile page") into a specific one-line
  description of what was actually done, in the same grammatical form.

## Hooks

Hooks are active as soon as the plugin is enabled.

- `no-bash-edits` — blocks editing files through Bash (Python/Node/Perl scripts, `sed -i`, heredocs,
  `echo > file`), so Claude uses Edit and Write and you see a normal diff. Writes to `/tmp`, command output
  redirects (`npm test > log.txt`), `cp`/`mv`, formatters and generators are allowed. Requires `python3`.

## Updating

Bump `version` in `.claude-plugin/plugin.json` on every release, otherwise users won't receive the update:

```shell
claude plugin update kp@kearisp
```
