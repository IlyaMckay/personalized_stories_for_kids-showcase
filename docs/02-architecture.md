# Architecture: one core, adapters around it, a test that holds the line

## The shape

```mermaid
flowchart LR
    subgraph Adapters["Adapters: translate, never decide"]
        TG["Telegram bot"]
        WEB["Website + JSON API"]
        ADM["Owner's cabinet"]
    end
    subgraph Core["Core: every rule, no framework"]
        ORD["ordering: who may order what"]
        PAY["payments / pricing / refunds / invoices"]
        GEN["pipeline: generate, judge, retry"]
        FUL["fulfilment: claim, deliver, recover"]
        ANK["anketa: facts about the child"]
    end
    subgraph Out["Ports and external services"]
        DB[("SQLite, WAL")]
        LLM["Models via OpenRouter"]
        MP["Mercado Pago"]
        ARCA["ARCA invoices"]
    end
    TG --> Core
    WEB --> Core
    ADM --> Core
    Core --> DB
    Core --> LLM
    Core --> MP
    Core --> ARCA
```

The dependency rule is one line: **arrows point inward.** An adapter knows the core; the core does not know any
adapter; two adapters never know each other. Everything shared is in the core.

Concrete consequences:

- The core's decisions come back as **frozen dataclasses** (`AskCast`, `TooMany`, `Refused`, `Started`, `Pay`, ...).
  Adapters render them with `match`. The bot and the site word the same decision with different screens and cannot
  disagree about what it was.
- A new channel is "one more adapter", not a new system. The website was added as a second front door to the same
  ordering, payment and delivery rules (moving the last shared rules out of the bot and into the core first, under a
  dedicated ADR). A third channel (WhatsApp) is planned the same way.
- A message from the core to a person when no chat is open goes through an **outbox** that chooses the channel
  (Telegram or e-mail).

## The processes

| Process | Role | What it must not do |
|---|---|---|
| Bot (exactly **one**) | The only executor: generates, delivers, recovers after a crash, picks up paid orders from the site | |
| Site | Accepts: sign-in, questionnaire, order, payment webhook; shows finished stories | Generate, or message Telegram |
| Cabinet | The owner: analytics, orders, refunds, inbox | The same as the site |

They talk through **the state of an order in the database**, not through calls. The site marks an order paid with a
compare-and-swap on a signed webhook; the bot polls and takes it. "One bot process" is a stated invariant: with two,
crash recovery could reclaim an order that is alive.

## The test that enforces it

[`samples/test_architecture.py`](../samples/test_architecture.py) reads the imports of every module from source
(including imports inside functions; nothing is executed) and fails if:

- the core imports a web or Telegram framework;
- an adapter imports another adapter.

It lists the adapters explicitly, so **any new module defaults to being core** and is held to the core's rules until
someone deliberately names it an adapter. That default is the point: the easy path is the safe one, which matters when
the one adding modules is an agent.

## Where the interesting engineering is

**Generation is a pipeline with two gates, and both block delivery.** Layer 1 is deterministic and free: language,
length, readability, structure, a stem-based lexicon, coverage of the facts about the child, and a leak check.
Layer 2 is a model judge against a versioned rubric. Local findings are patched in place; serious categories always
block; minor findings block only in a crowd, because a single verdict from the judge is noisy (two runs agreed 81% of
the time). On failure the retry shows the model its previous draft and the complaints, deliberately **without the
words that matched**, because naming them taught the model to swap a synonym and keep the scene.

**Orders never lose a paid story and never generate twice.** Payment confirms before generation; a failed generation
keeps the payment; after the configured number of failed rounds the refund is automatic. Delivery is its own fact,
separate from "generated". Startup recovery finishes paid-but-ungenerated and generated-but-unsent orders, and it
reads the Telegram backlog before polling, discarding everything except money facts.

**Money has one writer for each fact.** A price comes from a single function (`pricing.quote`) and the sale keeps
its `Quote`. A refund is a record, written in the same transaction as the state transition it belongs to; credit
notes, rechecks and the cabinet read those records, never the old fields. Every payment-provider write carries *our*
idempotency key and is sent once; no answer is "unclear", never a quiet second request.

**The bot watches itself.** An earlier bot of mine was taken over and filled with casino links, unnoticed for a long
time. So this one checks, on a timer and before it starts polling, that its token is the expected one, that no webhook
is set, and that its public description and command list are exactly what it published. Drift is reported and
restored automatically. A canary phrase is planted in every system prompt, and a leak check runs in the gate and
again immediately before sending; a leak means refund, not send.
