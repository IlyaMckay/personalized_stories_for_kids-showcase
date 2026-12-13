# Steering AI-driven development: a case study from a live product

This is a showcase. The real repository is private, because it runs a business: payments, invoices, a parents'
database. What is here is the part that matters to someone deciding **how I manage AI-driven development**:
the operating model, the decisions, the mistakes that became rules, and the evidence.

> **The product.** A Telegram bot and website that write a personalised Russian children's story for
> Russian-speaking parents abroad. The parent fills in a short questionnaire about the child, pays by card
> (Mercado Pago, in Argentine pesos), and gets one story. **Nobody reads a story before delivery.** Two automatic
> layers decide whether it goes out. In production, open to the public, since November 2026.

> **The way it was built.** The code is written by AI coding agents (Claude Code). I am the product owner and the
> engineering manager of that process: I set the goal, the constraints and the rules, I take the decisions that are
> mine (money, risk, product), and I make the agent prove its work instead of describing it.

## The numbers

| | |
|---|---|
| Application code | ~27,000 lines of Python (`app/`) |
| Tests | ~20,000 lines, ~1,100 test functions, an end-to-end suite that drives real updates through the real dispatcher |
| Architecture decision records | 21, each one binding: *code that contradicts an accepted ADR is a bug* |
| History | 674 commits in about three months (2026-09-06 to 2026-12-12), one person plus agents |
| Model calls | All through one provider (OpenRouter), every call recorded with model, tokens, dollars and the commit that made it |
| Money rails | Mercado Pago card pages, QR, subscription, a three-for-two bundle, automatic refunds, Argentine electronic invoices (ARCA Factura C and credit notes) |

## What to read first

If you have five minutes:

1. **[How I steer AI development](docs/01-how-i-steer-ai-development.md)**: the operating model, and a table of
   mistakes (mine and the agent's) and the standing rule each one produced.
2. **[Decisions worth looking at](docs/03-decisions.md)**: twelve decisions with the situation, what was chosen and
   why it is interesting. Several are cases where I overruled the agent, or the agent overruled my first idea.

If you have fifteen:

3. **[Architecture](docs/02-architecture.md)**: one core, three adapters, and a test that enforces it.
4. **[Measuring honestly](docs/04-measuring-honestly.md)**: what we measured before changing a prompt, the negative
   results written down as such, and a comparison that was due and could not be done.
5. **[`samples/`](samples/)**: the real artefacts: the project rules file the agent reads on every call, one ADR,
   the architecture test, a standing-rule memory, and a slice of the task ledger.

## What I would like you to notice

- **I designed for the absence of a human in the loop.** The business goal was income without me reading stories
  or approving orders. So the quality gate is two layers (a free deterministic one and a model judge against a
  versioned rubric), a failed generation keeps the payment, and after three failed rounds the refund is automatic.
- **I know where a tool stops.** The deterministic layer is documented as a *recall pre-filter, not the safety
  mechanism*, with an explicit instruction never to extend it into detection by word list. Safety lives in the layer
  that can understand context.
- **Irreversible actions are never taken by a model's judgement alone**: money, deletion and sending are taken by
  a person or by a rule fixed in code beforehand.
- **I kept a ledger of decisions the agent cannot quietly walk back.** Accepted ADRs are not edited; a change is a
  new ADR that says what it replaces. One of them (all-or-nothing refunds on a bundle) replaced another within a
  day, on a product judgement, and the replacement is written down with its price.
- **Negative results are recorded as results.** A cheaper writer model made each story *more* expensive, because
  the judge sent its output back. That row is in the measurements file with the date.
- **I make the agent spend my money deliberately.** Agents are the costliest path; the rule is: say what a long
  chain will cost, give the plan in a few lines, and wait for a yes. Reports come after each logical piece, not
  after a whole session.

## What is not here

Source code of the product, the prompts, the questionnaire, the live data, and anything that identifies a customer
or the business. The excerpts in `samples/` are real but trimmed of anything that does. Some documents in the
private repository are in Russian; those quoted here are translated.

---

*Author: add your name and contact here.*
