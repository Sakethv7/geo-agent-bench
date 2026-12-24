# Study 2 corpus log (ADR-035)

Each change to the pages or questions after the first free check goes here, with the search result before and after. No paid run exists yet.

## Check 1 (2026-11-26): no change

Pages: 60 from seed 20261126. Questions: `tasks/tasks_search.yaml`, draft. Frozen hash of this state: `59a039db23277e92`. The query is the question text. Command:

```bash
uv run searchbench search-check
```

| Task | Type | Rank of each needed page | All in top 5 | All in top 10 |
|---|---|---|---|---|
| s01 | lookup | FX-220B page 1 | Yes | Yes |
| s02 | lookup | Ostrel support 1 | Yes | Yes |
| s03 | multi_page | CD-210 page 1, industrial warranty 4 | Yes | Yes |
| s04 | multi_page | Ostrel list 39, OS-210 page 3, standard warranty 34 | No | No |
| s05 | compare | Calder list 40, Fernwick list 41, Ostrel list 42 | No | No |
| s06 | compare | the 3 current returns pages 1, 2, 3 | Yes | Yes |
| s07 | conflict | Fernwick returns 1 | Yes | Yes |
| s08 | conflict | CD-220 page 1 | Yes | Yes |
| s09, s10 | no_answer | no needed page | | |

**Decision by the ADR-035 rule.** The check does not find every needed page. So I add no harder case. The state can be frozen after you check the ground truth.

**What this already tells us about the pilot.** `answer-5` and `answer-10` use this same query. So we know before any paid run that they do not get all needed pages for s04 and s05. Pilot gate 3 (the tasks are not too easy) therefore passes by construction. It adds no new evidence in this pilot.

**Why s04 and s05 miss (a likely cause, not tested).** Both need the product list pages. 24 product pages also hold the words "maximum operating temperature". BM25 lowers the score of longer pages, and a list page is long.

## Check 2 (2026-11-27): question wording, after the ground truth check

The owner checked the 10 questions, answers and needed pages. They asked for one change: add "currently" to s07 and s08. They accepted all other items.

| Task | Old question | New question |
|---|---|---|
| s07 | How many days do customers have to return an unused item to Fernwick? | How many days do customers currently have to return an unused item to Fernwick? |
| s08 | What is the price of the Calder CD-220? | What is the price of the Calder CD-220 currently? |

I also changed the first comment line of the questions file. It no longer says "DRAFT". The pages did not change.

**Search result before and after.** The rank of every needed page is the same for all 10 questions. For s07 and s08, I also compared these ranks. All are the same.

| Task | Needed page | Pages that could mislead |
|---|---|---|
| s07 | Fernwick returns: 1 | Fernwick returns 2024: 4 |
| s08 | CD-220 page: 1 | CD-220 2024 sheet: 2 |

New frozen hash: `588f3946607771d0`. The old hash `59a039db23277e92` is no longer valid. `plans/s2-pilot.yaml` still says `TODO`, so the plan cannot start a paid run.

This change adds no harder case. So it does not use one of the 2 allowed rounds in ADR-035.
