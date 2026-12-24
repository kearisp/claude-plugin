---
name: step-plan
description: Turn a task file from .claude/plans/ into a step-by-step plan with checkboxes and work through it, one approved step at a time. Use only when the user explicitly asks to work by plan ("за планом", "склади план", "наступний крок") or references a file in .claude/plans/, never just because a task is big.
argument-hint: "<plan file> [step number]"
---

The user writes the task in `.claude/plans/NN-topic.md`: what to do, resources, related files. The plan is built in the same file, below the task. Write it in the user's language, including the headings and status marks from the layout below; if the file already has a plan, keep the wording it uses. If there is no plan in the file yet, build it; otherwise continue with the given or the next unfinished step.

## File layout

```markdown
<The user's task. Never change it.>

---

# Implementation plan

## Step 1. <Title> — DONE

- [x] <what was actually done>

## Step 2. <Title>

- [ ] <concrete sub-item>
- [ ] <concrete sub-item>

User decisions:
- <decision and why, only if it isn't obvious from the sub-items>
```

Concrete names, no filler, no code dumps, no instructions from this skill.

## Questions

Ask every question, approvals included, with AskUserQuestion, **one question per call**: the answer may change what is left to ask. Put the recommended option first and give the trade-off of each. Don't ask what the task, the code or the project's instructions already answer.

## Building the plan

1. Read the task, everything it references, and the related code with its tests.
2. Ask the questions that affect the implementation.
3. Write the whole plan at once, every step broken down into `- [ ]` sub-items. A step is a finished feature that leaves the app working, not a layer ("migrations only" is not a step). Sub-items cover everything it touches, including tests and a manual check.

Stop there; don't start the first step until the user has seen the plan.

## Working on a step

1. Check the step against the current code, ask questions if any are left, and update the sub-items.
2. Ask for approval as a separate question with a short summary of the final scope. Answers to earlier questions are not an approval. No application code before it.
3. Implement exactly the approved scope. If something new comes up or a decision has to change, ask.
4. Run the affected tests and the other checks the project requires; check the UI in the running app. If something could not be checked, say so.
5. Tick the sub-items and rewrite those that were done differently, so the text describes what actually exists. Mark the heading `— DONE`.
6. Report briefly and propose the next step.

## Moving a step to its own plan

When the user says a step is a separate task:

1. Create `NN-topic.md` with the next free number. Above `---` put the task: the related part of the original text in the user's wording, the resources it needs and a link to the original plan. Below it move the step's sub-items and decisions.
2. In the original plan leave only the heading, marked `— MOVED`, with a link to the new file. Fix the other steps if they depended on it.

Don't start working on the new plan unless asked.
