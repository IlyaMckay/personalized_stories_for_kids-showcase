# Steering AI-driven development: a case study from a live product

A Telegram bot and website that write a personalised Russian children's story for Russian-speaking parents abroad.
The parent answers a short questionnaire, pays by card, gets one story. **Nobody reads a story before delivery**:
two automatic layers decide. In production since November 2026.

The code is written by AI coding agents. I am the product owner and the manager of that process: I set the goal,
the constraints and the rules, take the decisions that are mine (money, risk, product), and make the agent prove its
work. The real repository is private because it runs a business; this one shows the part that matters for hiring.

| | |
|---|---|
| Code | ~27,000 lines of Python, ~20,000 lines of tests (~1,100 test functions) |
| Decisions | 21 architecture decision records, each binding: code that contradicts one is a bug |
| Pace | 674 commits in three months, one person plus agents |
| Money | Card payments, subscription, bundle, automatic refunds, electronic tax invoices |

## What to notice

- **Built for no human in the loop.** Two-layer quality gate, payment kept on failure, automatic refund after three
  failed rounds.
- **Knows where a tool stops.** The cheap deterministic check is documented as a pre-filter, not the safety mechanism;
  safety sits in the layer that understands context.
- **A model never takes an irreversible action alone.** Money, deletion and sending follow rules fixed in code.
- **Decisions cannot be quietly walked back.** Accepted ADRs are not edited; a change is a new ADR.
- **Negative results are recorded.** A cheaper writer model made each story *dearer*, because the judge sent it back.
- **Spending is deliberate.** The agent states the plan and cost of a long chain and waits for a yes.

## Read next

- [How I steer AI development, and the mistakes that became rules](docs/01-how-i-steer-ai-development.md)
- [Twelve decisions worth looking at](docs/03-decisions.md)
- [Architecture](docs/02-architecture.md) and [measuring honestly](docs/04-measuring-honestly.md)
- [Real artefacts](samples/): the agent's rules file, one ADR, the test that enforces the architecture
