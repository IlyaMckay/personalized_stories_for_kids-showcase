# How I steer AI development

The agent writes most of the code. My job is everything that decides whether that code is the right code, safe to
ship, and affordable: what we build, what we refuse to build, what counts as done, and how an agent's claim becomes
a checked fact.

The system around the agent has six parts. Each exists because something went wrong without it.

## 1. A rules file the agent reads on every call

[`samples/CLAUDE.md`](../samples/CLAUDE.md) is the project's contract. It is short on purpose: it holds the rules
most tasks need, and for each area it names the file with the details, so the agent reads that file when the task
touches the area. The reason behind a rule lives in a separate, frozen history file, with an instruction to read it
before changing a rule whose reason is not obvious.

Two properties matter:

- **Rules are written as invariants with a reason**, not as preferences. "Every racing transition is a
  compare-and-swap (act on rowcount 1); no unconditional overwrite of an order" is checkable. "Be careful with
  orders" is not.
- **The file is trimmed.** It is paid for on every call, so every line has to earn its place. A rule that no longer
  matters leaves the file and stays in the history.

## 2. Decisions as binding records

Architecture decision records (ADRs) are the long memory of the project. The policy is two sentences:

> An accepted ADR is not edited; an addition is a new ADR. Code that contradicts an accepted ADR is a bug.

This stops the most common failure of long agent sessions: a decision taken on Tuesday is quietly "improved" on
Thursday by an agent that has not seen Tuesday. Reversing a decision is possible, and visible: ADR-019 replaced a
section of ADR-018 the day after it was accepted (see [decisions](03-decisions.md#7-all-or-nothing-for-a-bundle)).

## 3. One task ledger

All deferred work lives in one file. A task is closed only when there is a check for it (a test, a measurement,
a screenshot), and then its row becomes one dated line in a "done" table with the check beside it. No struck-through
rows, no side notes. A [slice of it](../samples/task-ledger-excerpt.md) is in `samples/`.

The ledger also separates **debt** from **later, on condition**. When the agent summarised "what is left", it
included a conditional section as if it were debt; I questioned it, and the summary was corrected to count only what
is actually owed.

## 4. Checkpoints, because cost and quality both rise with unattended length

I do not let a long chain run unattended. The rule is written into the rules file:

- Before a long chain: the plan in a few lines, and what is expensive in it (agents, full test runs, large reads).
  Then wait for a yes.
- After each logical piece: what is done, what is next, what it costs.
- Spawning sub-agents is the costliest path: say so, and ask first.

The origin is a session where a whole usage limit went into one long silent run. The progress was invisible, the cost
was invisible, and the mistakes that came from rushing cost extra checking afterwards. The fix was not "be careful";
it was a structural rule about when the agent must stop.

## 5. Findings are candidates until verified

A quick survey by the agent produces candidates, not facts. After one repository survey I answered "verify the
findings and the edge cases" before allowing any cleanup. The check changed the plan: a "dead" type turned out to be
part of the writer's prompt, "40 modules missing from the map" was a misreading of what that document was for, and an
unmerged branch already conflicted with main. Deleting on the survey's word would have changed a prompt and lost
work.

The standing rule: report survey results as candidates; before proposing a removal, search the whole repository,
check what the removal drags along, and say what the check cannot see.

## 6. Documentation moves with behaviour

"Changed the behaviour, rewrote the documentation": in the same branch, before the report. This was a correction
after a reconciliation found dozens of stale statements ("the site is not deployed" three weeks after it was; rows
for a module that no longer existed; closed tasks still listed as open). Each stale line is wrong advice for the next
reader, and the next reader is usually the agent.

---

## Mistakes that became rules

| What went wrong | The standing rule it produced |
|---|---|
| A refund path read the *run-mode flag* instead of the order's own record. With the flag on, a real paid order was closed as refunded **without** refunding; with it off, a leftover dev order would have been "refunded" with a fake charge id. | **What was paid is the order's own fact, never the run mode's.** A run-mode flag may switch behaviour only for development orders. |
| An unconditional save of an order let a story that was stopped at delivery turn an already-made refund back into "failed" and pay it twice. | No unconditional overwrite of an order. Every racing transition is a compare-and-swap. The old save function was **removed**, not discouraged. |
| The agent made the bot refuse card sales when the exchange rate was unavailable. | "A safeguard that stops sales is worse than a slightly stale price." Keep the last known value, add a second live source, never refuse the sale. Then, when the agent proposed a hand-set emergency price in the config: a value that goes stale needs a human every six months, which defeats the point. Second live source instead. |
| The agent dropped the user id from a money alert "because the person asked to be forgotten". | A money event records who did it, and keeps that after deletion. Forgetting removes the child's data and the person's words, not the money trail. Anonymity stays for analytics. |
| The agent folded the structured questionnaire fields into free text to simplify the UI. | Structured fields are the reproducibility mechanism across models; free text only supplements them, never demotes them. |
| Python patches containing a backslash went through a shell heredoc. `\b` became a backspace character, twice in one day. | A rule with no exceptions: text with a backslash is written only with the editor tool, never through a heredoc, `sed` or a script. A pre-commit hook also refuses control characters in text files. |
| The writer prompt had grown to about 45 contradictory rules with a "warm and caring writer" persona; every story became a lesson. | Rewrite a prompt as one document instead of patching. Counted properties get numbers or ranges. Name the easy moves and the harder move that replaces each. Every prompt change bumps a version and is measured on the same profiles. |
| I was asked to read and comment on 14 generated stories after a prompt change. | Blind-read two or three pairs, not fourteen. For a new mode on top of a trusted product, one run on one borderline profile first. |
| The agent over-built machinery for cases that cannot happen on a running server. | "Do not build elaborate machinery for impossible cases; a plain technical guard is enough." Blocking is only for real danger to the customer or a legal stop the owner asked for. |

## What this is not

It is not "prompt the agent and hope". It is also not "review every line": at this size one person cannot, and the
product's own quality gate is built on the same belief. The approach is to make wrong things *structurally hard*
(a test that fails if the core imports a framework, a hook that refuses a control character, a database constraint
that makes a second gift impossible) and to keep my own attention for the decisions that are actually mine.
