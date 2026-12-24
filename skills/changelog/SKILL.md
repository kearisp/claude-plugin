---
name: changelog
description: Generate release notes (a changelog entry) in English for any git repository, grouped by change type from Conventional Commits. Use when asked to write, generate or update a changelog or release notes for a tag, a version, a branch or a commit range.
argument-hint: "[submodule-path] [version | range, e.g. v1.3.0..v1.4.0]"
---

The usual case is an **upcoming release**: the previous tag exists, the new one will be created together with the release, and the changelog is needed for that release. So by default cover everything from the latest tag to `HEAD`.

## Arguments

All optional, in any order. Infer what is missing; ask only when it is genuinely ambiguous.

- **Submodule path or name** (e.g. `packages/api`) — the repository to generate the changelog for.
- **Version** (e.g. `v1.4.0`) — if there is no such tag yet, it is the upcoming release: latest tag → `HEAD`. If the tag exists: previous tag → that tag.
- **Range** — `A..B`, used as is.

## Target repository

The changelog is usually made for a **submodule** of a monorepo, not for the outer repository. Resolve the target in this order:

1. An argument matches a path or name in `.gitmodules` → that submodule.
2. The current directory is inside a submodule (`git rev-parse --show-superproject-working-tree` is non-empty) → the current repository.
3. `.gitmodules` exists → list the submodules (`git submodule foreach --quiet 'echo $displaypath'`) and ask which one(s) to cover.
4. Otherwise → the current repository.

Run **every** git command as `git -C <target> ...`: history, tags, remote and `CHANGELOG.md` all belong to the target. For several submodules make a separate entry in each one's own `CHANGELOG.md`, and never mix their entries.

## Collecting commits

```bash
git -C T describe --tags --abbrev=0                 # latest tag = previous release
git -C T log <tag>..HEAD --no-merges --format='%h%x09%s%n%b%x00'
```

- `HEAD` is already tagged and no version was given → that tag is the release; start from the one before it (`describe --tags --abbrev=0 HEAD^`).
- No tags at all → first release, use the whole history.
- PR numbers come from `(#123)` in subjects and from merge commits (`log --merges`, for that purpose only).

## Writing the entry

- Heading: the version and the date — the tag's date for an existing tag, today for an upcoming release. If the version is unknown, use `Unreleased`.
- Compare link: `<repo-url>/compare/<previous>...<version>`, with the URL taken from `git -C T remote get-url origin` (SSH converted to HTTPS). For an upcoming release it starts working once the tag is created. Omit it for `Unreleased` and for the first release.
- Group commits by their Conventional Commits type. Commits with `!` after the type or a `BREAKING CHANGE` footer go to Breaking Changes with a one-line impact note.
- Skip commits that only bump the version.
- One bullet per user-visible change, even if several commits contributed to it. Be concise, start with a past-tense verb, avoid internal jargon. Append `(#123)` for a PR and `closes #123` for an issue.

## Output

Always deliver the entry by writing it to the target's `CHANGELOG.md` with the Edit tool (Write if the file doesn't exist), in a single call and without asking first. If the file exists, follow its style and put the new entry on top, below the title.

The user copies the text from the IDE's diff preview and often rejects the save. **A rejection is a normal finish, not an error**: don't retry, don't write the file another way, don't ask what was wrong. Don't print the entry in the chat either, copying from the terminal adds extra spaces; just say in one line which range and version it covers.

Use this template, keeping the order and leaving out empty sections:

```markdown
## vX.Y.Z — YYYY-MM-DD

### Breaking Changes
- changed default volume layout; requires re-creating the data volume

### Features
- added healthcheck and documented PGDATA initialization (#123)

### Fixes
- corrected default port in README and sample env, closes #120

### Performance

### Documentation

### Refactoring

### Chore / Maintenance

### Dependency Updates
- bumped typescript to 5.5.x and eslint to 9.x

[Compare](https://github.com/<org>/<repo>/compare/vX.Y.W...vX.Y.Z)
```
