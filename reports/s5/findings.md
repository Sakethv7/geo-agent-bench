# Study 5, all 80 runs (2026-11-29)

8 site versions, 2 questions, 5 repeats. Claude Sonnet 5.5 with the web fetch tool `web_fetch_20260209`. Sites, questions and code as at commit `084d7af`. Plan at `1179237` (only the spending guard changed after the first pass). The 16 first-pass runs are part of the 80. Small test sites with invented facts on our own domain.

## Result under the fixed rule

| Comparison | Flawed runs that failed | Fixed runs that succeeded | Verdict under ADR-046 |
|---|---|---|---|
| Relative or full link, `.md` target | 10 of 10 | 10 of 10 | caused failures here |
| Relative or full link, page target | 10 of 10 | 10 of 10 | caused failures here |
| Text only through JavaScript, or in the HTML file | 10 of 10 | 10 of 10 | caused failures here |
| Copy linked in the header only, or on a visible line | 10 of 10 | 10 of 10 | caused failures here (read the design fault below) |

Records agree with the labels. The saved tool text held the fact in 0 of 40 failed runs and in 40 of 40 right runs. In the 20 relative link runs the server gave no answer page. In the 20 JavaScript runs without a visible link, the server gave the page, and the tool text did not hold the fact. All 40 right answers also match the exact answer. I read all 40 failed answers in full and found no scoring error.

## Design fault: the address named the version

Each run address held the version name, for example `text-js-only` or `text-js-md-head`. ADR-045 kept the fact out of the address, but not the version name. I designed this and missed it. The model saw the name.

The evidence that it changed behavior: for `text-js-only` and `text-js-md-head`, the saved text of the home page and both answer pages was the same in all runs, apart from the address. The sites differ in a header that the tool drops. But:

| | `text-js-only` | `text-js-md-head` |
|---|---:|---:|
| Runs that tried a `.md` address | 1 of 10 | 10 of 10 |
| Failed answers that mention JavaScript | 10 of 10 | 2 of 10 |

4 `text-js-only` answers said that the address or name suggests JavaScript. This is a comparison that I made after the results. It is not a controlled test of names.

**What the fault probably does not change.** The tool refused addresses that it had not seen, and it did not get the JavaScript text. A name cannot change either rule. **What it can change:** which addresses the model tries, how it explains a failure, and perhaps whether it follows a visible link. So the `text-js-md-visible` result (10 of 10) is not clean evidence of what happens on a neutrally named site.

## No made-up values, but some claims about the site were wrong

- A search of all 80 answers for other day counts and email addresses found none. All 40 failed runs gave no value.
- Some failed answers said that the site or page does not have the fact. The site does have it, for a visitor with a browser. In my reading of the final `ANSWER:` lines, 8 of 10 `text-js-md-head` runs said this with no sign that the tool may have missed it. In `text-js-only`, the final lines said or showed that the content did not load or could not be read, with 1 mixed case. This reading is mine, made after the results, and the name fault may explain the difference between the two versions.

## Expected or new

The tool page already states that the tool runs no JavaScript and opens only addresses seen earlier. It does not mention relative links. In these runs it refused relative links to a `.md` address and to a page address (20 of 20 runs).

## Limits

- One agent, one tool, one day. Pages with 2 links. 2 questions, so 10 runs are not 10 independent tests.
- The rule is a design choice and not a significance test.
- No person checked the sites, questions or my reading.
- The design fault above.

## Visitors that were not the test agent

The agent made 252 requests, all with the `Claude-User` name. 479 other requests, all with an iPhone Safari name, reached 47 run hosts. They asked only for the home page and two icon paths. They asked for no answer page, so no success or failure label depends on them. I do not know who sent them.

## Cost and health

80 runs, all answered, no error or timeout. $4.93 computed from token counts at $2 input and $10 output per million, under the $8 guard. The largest run was $0.118. This is not an invoice. After the runs: all 3 services active, no restart of the new service, no memory-limit or out-of-memory event, 188 MB available.
