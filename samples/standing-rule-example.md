# A standing rule, as the agent keeps it (sample)

The agent keeps a small memory of the owner's corrections. Each entry has the same shape: the rule, **why** it exists
(the incident and the owner's reasoning), and **how to apply** it. The why is what lets the agent apply the rule to a
case the rule did not foresee.

---

**Rule.** After a quick survey of the repository, report results as *candidates*. Before proposing a removal, search
the whole repository and check what the removal drags along.

**Why.** After a survey the owner answered "verify the findings and edge cases" before allowing any cleanup. The check
changed the plan: a "dead" type turned out to be part of the writer's prompt; "40 modules missing from the map" was a
misreading of what the document was for; some "old summaries" were readers prepared for a planned page; an unmerged
branch already conflicted with main. A name-based scan finds candidates, not facts, and deleting on its word would have
changed a prompt and lost work.

**How to apply.** Report as candidates. Search scripts, templates, docs and deploy files. Check prompts, tests and
planned work in the task ledger. Say what the check cannot see. Then order the work by cost, cheapest first.

---

**Rule.** A recurring problem becomes a standing rule, not something rediscovered.

**Why.** The same shell-escaping failure happened many times in one session; the owner called it a known basic from his
other projects. A text with a backslash went through a heredoc twice in one day and `\b` became a backspace. The rule
became absolute, a hook now refuses control characters in text files, and a list of environment pitfalls (line endings,
path forms, which pre-commit hook silently rolls back a commit) is kept and extended whenever a new one appears.

**How to apply.** Follow the list by default. When a new recurring pitfall appears, add it at once.
