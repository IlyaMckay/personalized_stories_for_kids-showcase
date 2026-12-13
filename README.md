# A production service built by AI agents, run by me

I build software by directing AI coding agents. This is a case study: a live, paid service where agents wrote the
code and I ran the process: goals, constraints, decisions and verification. The product repository is private;
this page is what I would show you about how it was made.

**The product.** A Telegram bot and website that write a personalised Russian children's story for Russian-speaking
families abroad. A parent fills in a questionnaire, pays by card, and gets the story. No human reads a story before
it is delivered, so the system has to be safe and correct on its own. Live since November 2026, with card payments,
a subscription, refunds and electronic tax invoices in Argentina.

| Three months, one person plus agents | |
|---|---|
| Application code | ~27,000 lines of Python |
| Tests | ~1,100 test functions, including end-to-end runs through the real bot dispatcher |
| Architecture decision records | 21 |
| Commits | ~670 |

## How I run AI development

1. **One rules file the agent reads on every call: [CLAUDE.md](CLAUDE.md).** Invariants with reasons, not wishes.
   Kept short, because it is paid for on every call.
2. **Decisions are binding.** An accepted ADR is never edited, and code that contradicts one is a bug. That stops a
   Thursday session from quietly undoing Tuesday's decision.
3. **Every recurring mistake becomes a standing rule.** A refund routine once read a run-mode flag instead of the
   order, and closed a real order as refunded with no money moving. The rule now: *what was paid is the order's own
   fact*, and the function that allowed the bug was removed.
4. **Checkpoints, with the cost stated.** Before a long chain the agent gives the plan and what is expensive in it,
   then waits. Sub-agents only on approval. This came from one session that silently burned a whole usage limit.
5. **Agent findings are candidates, not facts.** A cleanup survey reported "dead code" that turned out to be part of
   the writer's prompt. Verifying before deleting changed the plan.
6. **Wrong things are made structurally hard.** A test fails if the core imports a framework, a database constraint
   makes a double gift impossible, a pre-commit hook refuses control characters.

## Decisions worth a look

- **No human in the loop, by design.** Every story passes two gates: a free deterministic filter, then a model judge
  working from a versioned rubric. A failed generation keeps the payment, and after three failed rounds the refund
  is automatic.
- **A model never takes an irreversible action.** Moving money, deleting and sending are decided by rules fixed in
  code.
- **Knowing where a tool stops.** The word-list filter is documented as a pre-filter only, and must not be grown into
  child-safety detection. Safety lives in the layer that understands context.
- **Overruling the agent's caution.** It stopped sales whenever the exchange-rate source was down. I required the
  last known rate plus a second live source: a safeguard that stops revenue is not free.
- **Product judgement over engineering elegance.** Refunds on a three-story bundle went from per-part shares to all
  or nothing within a day, as a new ADR replacing a section of the old one.
- **Measuring honestly.** A cheaper model made each story more expensive, because the judge kept sending its drafts
  back. That went into the record as a result. The judge itself was calibrated from blocking 82% of ordinary drafts
  down to 13%, while still catching every known-bad story.

**Architecture in one line:** one core and three adapters (bot, website, owner's dashboard). The core imports no
framework, and a test enforces it.
