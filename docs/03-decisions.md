# Decisions worth looking at

Twelve decisions from the project, each with the situation, what was chosen, and why it is interesting as evidence
of how the work is steered. Where I overruled the agent, or the agent's work forced me to change my mind, the entry
says so.

---

## 1. The safety gate knows its own limit

**Situation.** Every story is checked before it reaches a child's parent. The obvious cheap check is a word list.

**Decision.** Layer 1 is a deterministic filter and is documented as a *recall pre-filter, not the safety
mechanism*. The rules file says in so many words: do not extend it into grooming detection with a word list.
Grooming-shaped content is defined by the relation between characters, not by vocabulary, and an anatomy blocklist is
counterproductive because body-safety education needs plain body-part words. Real safety is in layer 2: a model judge
against a versioned rubric (secrecy pacts, isolation, exclusive gifts, desensitisation, unresolved threats, shame as
pedagogy). The rubric version is stamped on every evaluation.

**Why it is interesting.** The cheap tool is kept for what it is good at (it is free, so it runs first), and a written
prohibition stops a future agent from "improving" it into something that looks safe and is not.

## 2. An irreversible action is never a model's call

**Decision.** Money, deletion and sending are taken by a person or by a rule fixed in code beforehand: the automatic
refund after N failed rounds, delivery only after both gate layers pass. A final link check and a leak check run
immediately before sending, independent of the gate; if either fires, the answer is a refund, not a send.

**Why it is interesting.** It is the line between "AI in the loop" and "AI is the loop". The model judges stories; it
does not decide whether money moves.

## 3. Never build a safeguard that stops sales

**Situation.** The agent made the bot refuse card sales when the exchange-rate source was down, which looks prudent.

**What I said.** In substance: use the last known rate instead; you are stopping sales and that is unacceptable.
When the agent's next fix was a hand-set emergency price in the config, I rejected that too: a value that has to be
updated by a human every six months will be wrong the day I forget.

**Decision.** A second live source (two independent rate APIs), the last known value persisted in the database, an
alert after three days of silence. Blocking is reserved for real danger to the customer
or a legal stop the owner asked for.

**Why it is interesting.** Defensive engineering has a price when the business runs unattended, and the agent
defaults to the defensive side. Part of steering is knowing which defences are worth their cost.

## 4. What was paid is the order's own fact

**Situation.** A refund routine read the *run-mode flag* to decide how to refund. With the flag on, a real paid order
was closed as "refunded" without any money moving. With the flag off, a leftover development order would have been
refunded with a fake charge id.

**Decision.** `billing.funding(order)` derives how an order was paid from the order itself: card payment, Stars,
subscription, bundle, gift, or nothing. Refunds, credit notes, the cabinet and the owner's reports all route by that
one function. A run-mode flag may change behaviour only for development orders. The related rule: no unconditional
overwrite of an order exists any more; the old function was removed, not discouraged.

**Why it is interesting.** A class of bug is removed by making a wrong answer unrepresentable, then pinned by tests.

## 5. Structured fields beat free text

**Situation.** To simplify the questionnaire, the agent folded the structured fields (name, pets, siblings, interests)
into a single free-text box.

**What I said.** My job is exact reproducibility across different models, not "it varies". Free prose is interpreted
differently by each model; "pet: Lapka, dog" is read the same by all.

**Decision.** Structured fields are the reproducibility mechanism; free text only supplements them and never demotes
them. A small model separates a parent's own words into fields, plain code cleans the result (length caps, dedupe,
links dropped), and nothing is saved until the parent confirms a summary. The gate requires the real people and
animals of the child's life verbatim, and treats traits (shown in action, not named) separately because a word search
rewarded naming a trait and failed three of eight good attempts.

**Why it is interesting.** The same product requirement ("exactly, with any model") shaped the UI, the data model, the
prompt and the gate.

## 6. Prices follow a monthly list, in dollars

**Situation.** Every cost is paid in dollars; customers pay in a depreciating currency.

**Decision (ADR-020, ADR-021).** The price is a shop price derived from cost in dollars (models, fixed costs,
payment fee, a floor), at the day's rate, rounded to a price a person would put on a shelf ("4990, not 5010"). The
price list is reviewed on the first of each month with a dead zone (5%) and caps (+25% up, -15% down). An unscheduled
rise happens only if the peso weakens 15% on two readings in a row, or the price falls below cost. **Never down
outside the schedule.** Each order keeps the quote it was sold under, so a rate change never touches an order already
made. A running subscription follows the list, with a notice at least three days before the first charge at the new
amount.

**Why it is interesting.** A pricing policy with explicit asymmetry and hysteresis, written as a decision record, so
neither I nor an agent can improvise a price at 2 a.m.

## 7. All-or-nothing for a bundle

**Situation.** A "three for the price of two" bundle: one purchase, three stories written one after another. The first
design (ADR-018) refunded a *share* of the price for any part that failed, and kept writing the rest.

**What I said.** I did not like partially refunding at all. Either all or nothing.

**Decision (ADR-019, accepted the same day, replacing a section of ADR-018).** If any part fails after all rounds,
the whole bundle closes, the buyer gets the full amount back in one refund under one idempotency key, parts already
delivered stay with the parent, and not-yet-written parts are not written. One credit note for the whole amount.

**Why it is interesting.** A product judgement simplified the engineering (no shares, no remainders, several credit
notes per purchase) and the price of being wrong is written next to the decision: if the third part fails, the
parent keeps two stories and gets all their money back, which per the probe runs is rare. The earlier ADR was not
edited; it was replaced and cross-referenced.

## 8. A first story as a gift, and a comparison that is scheduled

**Situation.** After opening to the public, the first three new parents reached the order screen and none paid. They
paid before seeing what the service could do.

**Decision (ADR-014).** The first story is free, once per Telegram account, with no button and no price on the
screen. The gift is a ledger entry with a unique reference, so two quick taps give one gift (the database constraint
is the lock). The old free re-write is switched off by a **constant in code, not an environment variable**, because
the bot, the site and the cabinet read separate environment files and a switch there could differ between them.
E-mail-only accounts do not get the gift: they are made in a minute, again and again. The ADR also fixes a date for
a comparison (did gift receivers buy a second story?) and says what result would reverse the decision.

**Why it is interesting.** Cost is named (each gift is a real model bill), the abuse boundary is chosen deliberately,
and the evaluation is committed to before the data exists. When the date came, the data could not answer the
question; see [measuring honestly](04-measuring-honestly.md#a-comparison-that-could-not-be-made).

## 9. The bot looks at itself

**Situation.** An earlier bot of mine was taken over and filled with casino links, and it went unnoticed for a long
time.

**Decision.** A "watchtower" runs at startup (before polling) and on a timer. It checks that the token belongs to the
expected bot, that no webhook is set, and that the public description and command list are exactly what was
published. Drift is reported and restored automatically. A second process polling with the same token is detected from
the 409 conflict it causes. Urgent alerts reach the owner's phone, de-duplicated per hour.

**Why it is interesting.** A past incident became a design requirement, with an honest limit written next to it: with
the token, an attacker can change things between checks, so detection takes up to one interval, not zero.

## 10. The money trail outlives deletion

**Situation.** The agent wrote a money alert without the user id "because the person asked to be forgotten".

**What I said.** First write the activity and the id of who asked or did it; then allow forgetting. Otherwise any
dispute about money cannot be resolved.

**Decision.** Deletion removes the child's data, stories, ratings and the person's own words. Payment and refund
records, invoices and money alerts keep the id. The privacy text says so. Analytics (funnel, operations log) stay
anonymous.

**Why it is interesting.** It shows holding two principles (privacy and financial accountability) at once, and
placing the line where each belongs, instead of letting one rule swallow the other.

## 11. Money is tested live, with small sums, by someone who is not me

**Decision.** The payment provider's sandbox was abandoned. Real payments of small sums are made by a payer who is
not the owner, and the whole chain is checked: payment, story, invoice with the tax authority's authorisation code,
and a refund that actually reaches the payer's wallet. After a key change the service is restarted and that is stated.

**Why it is interesting.** The provider's test environment cost more than it gave: test and real accounts could not
be used together, the test seller rejected real payers, and live credentials were refused for API payments. A real
payment of a few pesos, refunded in full, worked on the first try. The live runs also found two things no document
had: only the account whose e-mail was given can pay a subscription, and the cancel status is spelled differently
from the documentation (the documented spelling returned an error). That produced a rule: *when the documentation
and reality may differ, put the check into the first live run, not into an open question in a decision record.* A
live check of the site's whole path (e-mail sign-in, questionnaire, order, payment, story in 72 seconds, invoice,
e-mail) is recorded with its date in the task ledger.

## 12. Retry feedback withholds the words that matched

**Situation.** When a draft failed the banned-lexicon check, the retry prompt told the model which words had matched.

**Observation.** The model swapped in a synonym and kept the scene. The word was fixed; the problem was not.

**Decision.** Retry feedback describes the failure without naming the matched words, and shows the model its previous
draft so it edits instead of starting over. The draft is carried across fulfilment rounds and stored on the order
until it is delivered or refunded (it is the child's story, so deletion erases it).

**Why it is interesting.** It is a small example of treating the model as a system to be probed and measured, not as
a colleague who will understand the intention behind a complaint.
