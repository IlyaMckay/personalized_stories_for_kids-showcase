# CLAUDE.md

*The rules file the coding agents work under, translated and trimmed of private details. The paths it mentions are
in the private repository.*

The rules most tasks need. Each section names the file with its details: read that file when your task touches the
area. The story behind a rule is in `docs/history.md` (frozen); read it before changing a rule whose reason is not
obvious.

## What this is

A Telegram bot and a site that write personalised Russian children's stories for Russian-speaking parents abroad. The
parent answers a questionnaire, pays, gets one story as one message. Nobody reads a story before delivery: two
automatic layers decide. Payments in Argentine pesos through Mercado Pago. All models through one provider.
Deployed only from `main` by one script that copies the database first and says "alive" or "NOT ALIVE" after the
restart; **a deploy is done only when it said "alive".**

## Working rules (the owner's standing rules)

- **Pause at checkpoints.** Before a long chain: the plan in a few lines and what is expensive in it (agents, full test
  runs, reading large files), then wait for the owner's OK. After each logical piece: stop and report what is done,
  what is next, what it costs. Only when the owner explicitly asks for everything at once, go on without stopping, and
  even then stop after the biggest piece. *Rushing through a whole session made mistakes that cost extra checking.*
- Agents are the costliest path: say so and ask before spawning one.
- Merge to `main`, push, deploy: only on the owner's word. Never `--no-verify`.
- Code that contains a backslash is written only with the Edit or Write tool, never through a heredoc, sed or a script
  (a `\b` became a backspace twice). Scripted edits write bytes, never text (CRLF on Windows).
- Never open `.env`; check only that a key is present. The live database: read-only or a copy; a write needs the
  owner's yes. Never print personal data. The invoicing key never leaves the machine.
- The bot never runs on the laptop with the live token (one bot process is an invariant).
- One model provider only. Another provider directly: only on the owner's decision.
- **Never build a safeguard that stops sales; no hand-set env values that go stale** (keep the last known value, use a
  second live source).
- Payments are tested live with small sums, the payer is not the owner; never the sandbox. Restart the bot after a key
  change and say so.
- **An accepted ADR is not edited (an addition is a new ADR). Code that contradicts an accepted ADR is a bug.**
- Internal names are not renamed for looks (the bundle is one word in code, another for parents).
- One task list; done work becomes one line in "Done".
- Old code in `archive/` is unused, not linted or tested; do not work in it.

## Architecture (module map, decisions: `docs/architecture.md`, `docs/adr/`)

- One core, adapters for the bot, the site and the cabinet; the core never imports a framework (enforced by a test).
  Core decisions return frozen dataclasses; adapters render them with `match`.
- **Saving and notifying are two facts: mark "told" only after the message went.** An irreversible action (money,
  deletion, sending) is taken by a person or by a rule fixed in code, never by a model's judgement alone.
- Storage: SQLite, validated JSON in text columns, every value a `?` parameter.

## The story (details: `docs/story.md`)

- One story = one message, at most a fixed character cap *as delivered*; Russian only.
- Structured questionnaire fields are the reproducibility mechanism; free text only supplements them, never demote the
  fields. Nothing is saved until the parent confirms the summary.
- Both gate layers block delivery. **Do not extend the deterministic layer into grooming detection with a word list.**
- A prompt or rubric change: bump its version, run the batch probe on the same profiles, give the owner two or three
  blind pairs.

## Orders and money (all invariants: `docs/orders-and-money.md`; read it before touching orders, payments, refunds, subscriptions, bundles or invoices)

1. Generate only after the payment is confirmed; a failed generation keeps the payment; after the configured number of
   attempts the refund is automatic. A model service that does not answer is waited for first, never spending a round.
2. Every racing transition is a compare-and-swap (act on rowcount 1); no unconditional overwrite of an order; delivery
   is its own fact.
3. **What was paid is the order's own fact; refunds route by it, never by the run mode.**
4. Every payment-provider write carries our idempotency key and is sent once; no answer is "unclear".
5. One bot process; every pressed button loses its keyboard (so a double tap has nothing to press).
6. A refund is a record, written in the transaction of the transition it belongs to; whoever needs to know what went
   back reads the records, not the old fields. A price comes only from one function, and the sale keeps its quote. A
   message from the core where no chat is open goes through an outbox.

## Elsewhere

- The bot's own safety (watchtower alerts, liveness, the guard, the leak canary): `docs/operations.md`.
- Data and privacy (what deletion erases, logs and retention, who receives what): `docs/data.md`. A new recipient of a
  parent's data is named in the privacy document before it goes live.
- Measured results with dates: `docs/measuring.md`; **anything not listed there is not measured.**
- Tests: unit tests per module; one end-to-end suite drives real updates through the real dispatcher (handler-level
  tests miss what breaks a live bot); every test has its own temporary database, so a test never opens the live one.
  Scripts that spend model calls are not in CI; run on purpose.
