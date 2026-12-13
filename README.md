# Siuzhetno — a paid service where every process is designed not to fail

**Try it:** [siuzhetno.com](https://siuzhetno.com) · Telegram [@siuzhetno_bot](https://t.me/siuzhetno_bot)

**Code:** private. Read access for an interviewer on request.

A Telegram bot and website that write a personalised Russian children's story for Russian-speaking families abroad. A parent answers a short questionnaire, pays, and gets the story. Open to everyone since November 2026, with card and QR payments, a subscription, refunds and electronic tax invoices in Argentina.

I designed the service and its rules; AI agents wrote the code under them. My background is IT service management, and I approached this the same way: find where the process can break, then make that failure impossible or visible.

## Money in an inflationary economy

Prices are in Argentine pesos, costs are in dollars, and the peso moves every week.

- **Price follows cost, but not every tick.** The peso price is calculated from the dollar cost at the day's rate, taken from two independent sources. A monthly price list is reviewed on the 1st with a 5% dead zone and a cap on each move. Between reviews the price can only rise, and only if the peso has weakened 15% on two readings in a row or the story would sell below cost.
- **No safeguard that stops sales.** If a rate source is down, the last known rate stays and a second source is checked. A jump of more than 25% is accepted only when both sources agree.
- **The customer hears first.** When a subscription price changes, the parent is told at least three days before the next charge, and Mercado Pago gets the new amount only after the message went out. If the parent cannot be reached, the old price stays.
- **Payments for people without local cards.** Families abroad often have no Argentine card, and foreign bank apps would not pay an Argentine QR code. Crypto wallets do. A QR flow was added for them and tested live with a real payer.
- **Every payment is accounted for.** Every write to Mercado Pago carries an idempotency key and is sent once; an unclear answer is checked, never retried blindly. Tax invoices (Factura C) and credit notes are issued automatically through ARCA, each refund is a record tied to its credit note, and a duplicate or orphaned payment is returned by rule.

## No human reads a story before the child does

- **Two gates before delivery.** A deterministic filter, then a model judge working from a versioned rubric. Both must pass.
- **A model never makes an irreversible decision.** Money, deletion and sending are decided by people or by rules fixed in code.
- **Failure costs the parent nothing.** A story is generated only after payment. If the model service is down, the order waits instead of burning an attempt; after three failed rounds the refund is automatic.
- **Knowing where a tool stops.** The word-list filter is documented as a pre-filter only and must not grow into child-safety detection.
- **Changes are measured, not felt.** Conditions are written down before each run, and negative results are recorded like wins. The judge was calibrated from blocking 82% of ordinary drafts down to 13% while still catching every known-bad story. A cheaper model turned out to make each story more expensive, because the judge kept sending its drafts back, so the default stayed.

## Security and privacy

- **Threat model mapped to [OWASP Top 10:2025](https://owasp.org/Top10/) and [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/).** For every item: what the threat looks like in this service, the measure, and the test that checks it. An item without a test counts as not done.
- **Examples:** the payment webhook is accepted only with a valid signature and a matching amount; the Telegram sign-in is tested against a fake provider with forged keys, wrong audience and `alg: none`; dependencies are pinned by hash and audited in CI; parent input reaches the model as material, never as instructions; the model has no tools, network or database access.
- **Privacy by default.** `/delete` erases everything personal and first offers the stories as a file; payment records stay without personal data. Logs never hold a parent's words, query strings or exception messages. Voice is never written to disk. Every outside service that receives a parent's data is named in the privacy policy before it goes live.
- **Isolation in production.** Each service runs as its own system user with its own secrets file.

## Operations

- A watchdog checks every five minutes: the bot's identity, its public profile (restored automatically if it drifts), refund spikes, paid orders stuck for 30 minutes, the model balance, repeated model failures. A network blip alerts only after three failed checks in a row; a revoked token alerts at once.
- Orders interrupted by a restart are recovered automatically. A deploy copies the database first and is complete only when the service reports itself alive.

## How I run AI development

- **One rules file the agent reads on every call:** [`CLAUDE.md`](CLAUDE.md), invariants with their reasons. Short, because every line is paid for on every call.
- **Decisions are binding.** 21 accepted architecture decision records. An accepted ADR is never edited, and code that contradicts one is a bug.
- **A recurring mistake becomes a rule.** A refund once routed by a run-mode flag instead of the order and closed a real order with no money moving. Now what was paid is the order's own fact, and the function that allowed the bug is gone.
- **Checkpoints with the cost stated.** Before a long chain of work the agent gives the plan and what is expensive in it, then waits.
- **Agent findings are candidates, not facts.** A "dead code" report turned out to be part of the writer's prompt; checking before deleting changed the plan.

## Architecture

One core and three adapters: the bot, the website and the owner's dashboard. The core imports no framework, and a test enforces it. Python, SQLite, Mercado Pago, ARCA, OpenRouter, Hetzner, GitHub Actions; about 1,100 tests, including end-to-end runs through the real bot dispatcher.
