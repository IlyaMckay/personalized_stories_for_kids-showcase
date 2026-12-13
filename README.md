# сюжетно — a live product built with AI agents

**Try it:** [siuzhetno.com](https://siuzhetno.com) · Telegram [@siuzhetno_bot](https://t.me/siuzhetno_bot)

**Code:** private. Read access for an interviewer on request.

I build software by directing AI coding agents. I set the goals and constraints, make the decisions, and check the result. The agents write the code. This page shows how that process works on a real, paid product.

## The product

A Telegram bot and website that write a personalised Russian children's story for Russian-speaking families abroad. A parent answers a short questionnaire, pays, and gets one story as one message. Nobody reads a story before it is delivered, so the system has to be safe and correct on its own.

Open to everyone since 9 November 2026. Card and QR payments through Mercado Pago, a subscription, a three-story bundle, automatic refunds and electronic tax invoices (ARCA, Argentina).

<!-- Screenshots: docs/img/story.png (a delivered story), docs/img/cabinet.png (owner's dashboard), docs/img/tests.png (green CI run) -->

| | |
|---|---|
| Time | ~3 months, one person plus agents |
| Code | ~27,000 lines of Python, ~670 commits |
| Tests | ~1,100, including end-to-end runs through the real bot dispatcher |
| Decisions | 21 architecture decision records |
| Stack | Python, SQLite, Pydantic, OpenRouter, Mercado Pago, Hetzner, GitHub Actions |

## How I run the agents

**One rules file, read on every call.** [`CLAUDE.md`](CLAUDE.md) holds the invariants with their reasons. It stays short because every line is paid for on every call. Details live in separate docs, and the rules file says when to read them.

**Decisions are binding.** An accepted ADR is never edited; a change is a new ADR. Code that contradicts an accepted ADR is a bug. This stops one session from quietly undoing another session's decision.

**A recurring mistake becomes a rule.** A refund routine once checked a run-mode flag instead of the order, and marked a real order as refunded with no money moving. Now what was paid is stored on the order itself, refunds route by it, and the function that allowed the bug is gone.

**Checkpoints with the cost stated.** Before a long chain of work the agent gives the plan and what is expensive in it, then waits. Sub-agents only on approval. This came from one session that used a whole usage limit without asking.

**Agent findings are candidates, not facts.** A cleanup survey reported "dead code" that turned out to be part of the writer's prompt. Checking before deleting changed the plan.

**Wrong things are made structurally hard.** A test fails if the core imports a framework. A database constraint makes a double gift impossible. Every racing state change is a compare-and-swap. A pre-commit hook rejects control characters, after a `\b` in a script turned into a backspace twice.

## Decisions worth a look

- **No human in the loop, by design.** Every story passes two gates: a free deterministic filter, then a model judge working from a versioned rubric. A failed generation keeps the payment; after three failed rounds the refund is automatic.
- **A model never takes an irreversible action.** Moving money, deleting and sending are decided by people or by rules fixed in code.
- **Knowing where a tool stops.** The word-list filter is documented as a pre-filter only and must not grow into child-safety detection. That job belongs to the layer that understands context.
- **Overruling the agent's caution.** It stopped sales whenever the exchange-rate source was down. I required the last known rate plus a second live source. A safeguard that stops revenue is not free.
- **Product judgement over neat engineering.** Refunds on the three-story bundle went from per-story shares to all-or-nothing within a day, recorded as a new ADR.

## Measured, not guessed

Every change to a prompt, rubric, threshold or model is measured on a fixed set of profiles, with the conditions written down before the run. Negative results are recorded the same way as wins. Some results:

- **Judge calibration:** blocking of ordinary drafts went from 82% to 13%, and all five hand-rated flawed stories are still blocked. Two runs of the judge agree 81% of the time, so one run is never treated as proof.
- **Cheaper is not cheaper.** With lower model effort each attempt cost less, but the judge kept returning the drafts: 1 of 3 stories delivered, at five times the cost. A cheaper writer model showed the same pattern on 15 profiles. The default stayed.
- **Writer comparison:** four alternative models on 15 profiles, $4.86 in total. None beat the current writer.
- **Load test (mock):** 60 and 200 parents at once, 0 lost, 0 doubled, 0 delivered to the wrong family.
- **Live payments:** QR payment, signed webhook, story on the first generation, tax invoice issued, refund back in the payer's wallet within minutes, with a real payer other than me.

## Architecture in one line

One core and three adapters: the bot, the website and the owner's dashboard. The core imports no framework, and a test enforces it.
