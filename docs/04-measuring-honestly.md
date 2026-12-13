# Measuring honestly

The product's quality cannot be read off a dashboard, so the rule is: **a prompt or model change is judged by a run
that was planned before it started, on the same inputs, and written down with the result, good or bad.** Anything not
in the measurements file is not measured.

## The harness refuses to run without a plan

- A batch run starts only if a filled `PLAN.md` is in its output folder (what is compared, what counts as better, when
  to stop, two confirmation runs). The plan's SHA-256 goes into the run's manifest.
- Every result line carries the date, commit, protocol version and the SHA-256 of the profile file. The report tool
  **refuses to sum lines from different runs**.
- Every generation attempt in production is recorded with the writer's and judge's model *as the response named it*,
  the backend, the prompt and rubric versions and the commit. A response from a different model family than the one
  requested is logged as a mismatch.
- Two rules written down for how results may be described: bad and negative results are recorded as such, and a
  past estimate that proved wrong is corrected in place with the date of correction, not erased. And: **two runs are
  not a confirmed improvement**. Without a second declared run and a read by eye, the wording is "the run showed",
  not "got better".

## Results, including the ones that went against me

| Date | What was run | Result | What I took from it |
|---|---|---|---|
| 2026-10-17 | 15 realistic profiles, writer + judge, full pipeline | 15/15 delivered, 14/15 within two generations, 2.8 model calls and $0.27 per story | The baseline. Later claims are compared against it. |
| 2026-10-24 | 44 more profiles (families, single children) | Families 14/15 at 2.8 calls and $0.335; singles 28/29 at 2.5 calls and $0.238 | Both failures were the *gate*, not the writer: a verb in one aspect did not match the same verb in the other. Fixed by dictionary-form matching, and by sending a "only the material search failed" story to the judge instead of rejecting it. |
| 2026-10-30 | Same writer through the production provider, 3 profiles | 3/3 first try, 2.0 calls, $0.16 per story | Only three profiles, so not a like-for-like claim; it justified moving to the production path, nothing more. |
| 2026-10-30 | Same 3 profiles with the model's effort turned down | **1/3 delivered, 13 attempts, $0.82 for the one story** | A cheaper attempt is not a cheaper story: the judge returned the output with 2-3 findings each time. The default stays. |
| 2026-11-09 | Four alternative writer models, 15 profiles | Best alternative 13/15 at 3.6 attempts; others 8/15 and 2/15; one stopped by me at 1 of 72 attempts | No candidate beats the incumbent. $4.86 spent to learn that. |
| 2026-11-09 | A cheap model with a prompt written for it | Layer 1 alone 14/15, but through the real judge 8/15 delivered at $0.12 each | The same lesson twice: **a cheaper writer whose story the judge sends back makes the story dearer.** (The run's second half also hit the provider's 402 when the balance ran out, so 8/15 understates it; the returns came before that.) |
| (calibration) | The judge on ordinary attempts and on five hand-rated flawed stories | Blocking of ordinary attempts 82% -> 13%, all five flawed stories still blocked; two runs of the judge agree 81% | A judge that blocks everything is as useless as one that blocks nothing. And one verdict is noisy, so minor findings block only in a crowd. |
| 2026-11-09 | A narrowed rule of layer 1 replayed over saved stories | No story changed its result | Rule changes are replayed on real data before they go live. |
| 2026-10-17 | Load test: 60 and 200 parents ordering at once (mock model) | 0 lost, 0 doubled, 0 stories sent to the wrong parent | The limit is throughput of the model provider, not correctness. |

## A model that audits the dialogs, and the limits I put on it

A script replays 15 scripted conversations (88 steps) through the real dispatcher and real parser, checks plain-code
expectations, and has a second model read each dialog as a careful parent would. Its rules of use:

- **Its findings are leads, not verdicts.** The first run produced false alarms (an "empty" questionnaire that had just
  been saved; internal field names read as facts) and called a design choice an invention. The harness was changed to
  print what is actually saved.
- It is **not in CI and not in the running bot**: it spends model calls, so it runs on purpose.
- Its first run also crashed every answer, for a reason worth keeping: the command-line client received the JSON
  schema with Cyrillic escaped (six characters a letter, 28,694 in total), and the command crossed Windows' command
  length limit. Unescaped it was 10,054. A client that cannot start is now a failed parse with a retry button, not a
  crash.
- A rule for the scenario set: **add a scenario for every failure found in live use.**

Not measured, and said so in the file: the cheap parser model beyond that audit (no numeric baseline), and prompt
changes after the last recorded run.

## A comparison that could not be made

The decision to give the first story free (ADR-014) fixed a date: two weeks after release, compare how many gift
receivers bought a second story, and reconsider if almost none did.

On the date I had the agent read the live database, read-only, counting only. The finding was not the comparison, it
was that there was **nothing to compare**: no gift had been given since release, because no new parent from that
channel had reached an order in that time. The traffic was the constraint, not the conversion.

What I recorded instead of a number:

- the result ("no numbers possible") with the date and how it was read;
- that this says nothing for or against the gift;
- a new trigger for the comparison (ten gifts used, or a month after the traffic work, whichever comes first);
- the next step: the traffic work itself.

I would rather have an honest "no data" with a new trigger than a conversion rate computed from one parent.
