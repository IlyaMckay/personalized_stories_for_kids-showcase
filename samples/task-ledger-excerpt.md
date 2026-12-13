# Task ledger (sample slice, translated and trimmed)

The real file is the single source for what is left to do and what has been done. The rules at its head: all deferred
work is written here, not in side notes; a task is closed only when there is a **check** (a test, a measurement, a
screenshot), and then its row leaves the open tables and becomes one dated line in "Done" with the check beside it.
There are no struck-through rows.

## Open (excerpt)

| # | What | Check that closes it |
|---|---|---|
| 5.2 | Link card (OpenGraph) done; structured markup (`schema.org`) done and live; Google's Rich Results Test passed. **Left:** the owner looks at the link card in Telegram. | The card seen by the owner |
| 5.4 | Done on the branch: "How much does it cost" on the main page with today's prices, questions, markup, `/llms.txt`. **Left:** measurement. | Ask 3-4 AI search engines about personalised Russian stories for a child abroad: now, and a month after opening to search |
| 7.20 | Remainder of the price ladder: the "three for two" bundle. Deployed and on since 2026-12-02. **Left:** a live purchase by someone who is not the owner (three stories arrive in turn, the invoice is issued). | A live bundle purchase |
| 7.43 | First story as a gift (ADR-014). Built, tested, live. The comparison "gift -> second purchase" was done on 2026-12-09 and gave no numbers (no gift given); next comparison at ten gifts used or a month after opening to search. **Left:** a live check from a Telegram account with no orders. | Live check; the comparison recorded with numbers |

## Done (excerpt)

| Date | What | Check |
|---|---|---|
| 2026-12-09 | 7.43: the gift comparison has no numbers: the gift was not given once in 17 days because no new parent from the channel reached an order. The gift stays as is; the comparison is moved to a new trigger. | Read-only count on the live database (a script run as the service user, SQLite opened `mode=ro`, schema setup disabled; counts only) |
| 2026-12-08 | Release: the main page in the words of a search; today's prices come from the same function a payment uses (never kept from before); questions the page shows are the questions in the markup (a test compares them); a price list that changes shows on the page at once; what is not on sale today is not named; with no rate, no price is named and the page still opens. | `deploy.sh`: "alive"; no warnings or errors in the logs after restart; live pages checked; Google's Rich Results Test valid for product, merchant listing and organisation |
| 2026-12-08 | Found and fixed a live bug during reconciliation: the bundle's conditions had been missing from the site since the day the bundle went on sale (a generator skipped them). | Terms 1.8 and refunds 3.6 live on the site |
| 2026-12-08 | Task list reconciled against reality: every release verified present in "Done"; two tasks closed because the code and a live check already proved them; one task dropped by the owner after a cost-benefit argument. | Each closure cites its own evidence |

## Why this file matters

The agent starts every session without memory. The ledger and the decision records are what make a session continue
the project instead of re-deriving it. A closed task without a check does not exist.
