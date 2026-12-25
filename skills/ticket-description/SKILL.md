---
name: ticket-description
description: Replace a generic ticket title (e.g. "Updating profile page") with a specific one-line description of what was actually done, in the format "TICKET-123: <what was done>". Use when asked for a "normal"/"proper" description of one or more tickets ("нормальний опис", "зроби опис").
argument-hint: "<TICKET-ID: current title> ..."
---

For each ticket output one line and nothing else:

```
TICKET-ID: <what was done>
```

- Take the content from the actual change (the diff, the git log, this conversation), not from the wording of the task.
- Keep the language and grammatical form of the current title: "Updating X" → "Fixing Y", not "Fixed Y".
- Describe the result, not the problem: "Applying IP whitelist changes immediately", not "IP whitelist changes are not applied".
- One short sentence without code-level details.
- Tickets with the same title get different descriptions, each for its own part of the work. If it is unclear which change belongs to which ticket, ask.

## Example

```
PROJ-101: Updating profile page
PROJ-102: Updating profile page
PROJ-103: Updating dashboard access
```

becomes

```
PROJ-101: Fixing username being overwritten when updating first or last name
PROJ-102: Adding validation to reject blank first and last name values
PROJ-103: Restricting dashboard access for users with the Viewer role
```
