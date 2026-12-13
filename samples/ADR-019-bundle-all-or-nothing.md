# ADR-019. Bundle: all or nothing

*(Translated from the private repository. This is the whole record, as written.)*

**Status:** accepted, 2026-12-01 (owner: "I really don't like that we partially refund something. I would do either
all or nothing"; the texts were approved the same day). Supplements ADR-018 (accepted, therefore not edited):
replaces its section 3, the refund of a failed part's share, and everything that follows from it.

## Context

- ADR-018: a bundle is one purchase and three order-parts written one after another; a part that does not come out
  after all rounds refunds its third, and the following parts are written anyway.
- The owner, 2026-12-01: no partial refunds. First he suggested refunding everything after the second failure of three,
  then settled on "all or nothing".
- The bundle has not been on sale for a day; there are no bundle purchases in the live database. There is nothing to
  migrate except the code of the working branch.

## Decision

1. **Any part of a bundle that fails after all rounds closes the whole bundle:** the parent gets the full amount back in
   one refund, parts not yet written are not written. Parts that already arrived stay with the parent.
2. **Money.** The failed part's transition (compare-and-swap, failed to refunded, release in the ledger) and the
   closing of the bundle (purchase paid to refunding by compare-and-swap, waiting parts paid to refunded with a
   release each, the remainder as one expiry record, one `refunds` record for the whole amount) happen in **one
   transaction**. Then one request to the payment provider for the whole payment with the same key, however many times
   it is retried. Answer received: the purchase becomes refunded. Refusal or no answer: the part goes back to failed,
   the executor asks again with the same key, and the bundle stays in refunding: no part is written any more.
3. **Invoices.** One invoice for the purchase; for the refund, one credit note for the whole amount.
4. **Everything else in ADR-018 is unchanged:** three orders in one transaction, the queue of parts, the price, who it
   is sold to and where, linking of accounts.

## Consequences

- **Simpler:** no shares, no "remaining N pesos", no several credit notes for one purchase; a parent pays for a bundle
  only if they get all three stories.
- **The price of a mistake is ours:** if the third part fails, the parent keeps two stories and gets all the money
  back. From the writer's probe runs each part passed within one or two of three rounds, so this is a rare case.

## Checks

- Failed part 1: the whole amount refunded in one request with the bundle's refund key; parts 2 and 3 refunded, never
  written; the bundle's ledger is zero.
- Failed part 2 or 3: the same; the parts that arrived stay fulfilled.
- The provider refuses: the part is failed again, the bundle stays in refunding, the next part is not taken; a retry
  uses the same key, one refund.
- One credit note for the whole amount.

## Open questions

- None.
