# ai-workspace-template

**How to run an AI coding agent on real work without babysitting it.**

Not prompts. Not a framework. A working method plus the files and automatic checks that
enforce it — the thing I actually use to ship client software as somebody who is not a
developer.

I audited **123 of my own AI work sessions**. **42% of them contained a correction** — me
saying some version of *no, that's not what I meant*. Almost none of those were the model
being stupid. They were briefs with no definition of done, decisions nobody had actually
made, and mistakes that got resolved instead of automated.

This repository is what I changed. ([The full write-up.](https://lucasphuc.pages.dev/writing/read-123-of-my-own-work-sessions/))

---

## The method, in four rules

### 1 · Plan and build never share a session

One session does nothing but research the problem and ask questions. It produces a written
plan and an execution prompt, **and then it stops**. A different session, opened fresh, does
the building.

This sounds like ceremony. It is the highest-leverage change on this list. A planner that
cannot start building has nowhere to hide a vague decision behind a plausible first attempt.
It has to write the decision down — and once it is written down, you can see it is wrong.

### 2 · Approvals go at the front and the back, never in the middle

Every question the planner has goes into **one batch**, asked before anything starts. You
answer them in one sitting with your full attention. Then the build runs to the end while
you do something else.

Anything irreversible — going live, deleting, sending a message, spending money — is
**queued in `pending.md` and skipped**, not asked about mid-run. You come back to a finished
job and one short list of decisions.

### 3 · Files are the memory, not the chat

Four files per project. If the conversation is lost, nothing is lost.

| File | Holds |
|---|---|
| `pending.md` | Raw ideas, and the irreversible things waiting for a human |
| `plan.md` | The locked plan, including the pass numbers |
| `state.json` | Where the work actually is right now |
| `report.md` | What was built, what the numbers say, what went wrong |

Copy [`project-kit/`](project-kit/) into any new project. That is the whole ritual.

### 4 · A mistake becomes an automatic check, not a resolution

"I'll remember next time" is a promise made by a tired person about a future tired person.
When something goes wrong, the fix is a check that runs by itself.

Three real ones are in [`hooks/`](hooks/), each of which exists because something burned me
exactly once:

| Hook | Catches |
|---|---|
| `check_diacritics.py` | Vietnamese text that has lost its accent marks. This shipped once, in a quote, on a public page. |
| `readiness_gate.py` | A reply claiming a build is done without a GREEN / BLOCKED / NOT READY status and a pass number. |
| `pass_number_gate.py` | A plan with no measurable definition of "it worked", written before the work starts. |

They are plain Python, no dependencies, and they **warn rather than block**. A gate that
blocks gets disabled on a bad afternoon; a gate that shouts stays switched on.

---

## Use it

```bash
git clone https://github.com/imnumber1234/ai-workspace-template
cp -r ai-workspace-template/project-kit  my-project/
cp    ai-workspace-template/CLAUDE.md.template  my-project/CLAUDE.md
```

Wire the hooks into [Claude Code](https://claude.com/claude-code) by pointing
`.claude/settings.json` at them:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      { "hooks": [{ "type": "command", "command": "python hooks/readiness_gate.py" }] }
    ],
    "PostToolUse": [
      { "matcher": "Write|Edit",
        "hooks": [{ "type": "command", "command": "python hooks/check_diacritics.py" }] }
    ]
  }
}
```

Each hook reads the tool payload as JSON on stdin, prints any warning to stderr, and always
exits 0. They work the same way under any agent runner that can call a command.

---

## The two-terminal loop

```
Terminal A — PLAN                        Terminal B — EXECUTE
────────────────────                     ───────────────────────
research the real problem                approve once, at the start
ask EVERY question in one batch    ───►  run to the end, unattended
write plan.md + the pass numbers         queue anything irreversible
output the execution prompt              write report.md
STOP. Do not build here.                 stop only when there is nothing left
```

The rule that makes it work: **the plan is not finished until the execution prompt for the
other terminal is written out in full.** A plan that ends in "and then implement it" is a
plan that has not made its decisions yet.

---

## What this is not

It is not a prompt library, and it will not make a weak model strong. It is the scaffolding
that stops a strong model from confidently building the wrong thing while you are not
looking — which, in my measured experience, was 42% of the problem.

---

MIT licensed. Built by [Lucas — Nguyễn Trần Tiến Phúc](https://lucasphuc.pages.dev),
who runs client software on exactly this.
