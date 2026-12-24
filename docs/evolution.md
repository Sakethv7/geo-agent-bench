# Evolution log

## Visual Level

```mermaid
flowchart TD
    A[E1: check what our search finds] --> B[E2: add visibility and agent cost to the goal]
    B --> C[E3: test page changes in our own search]
    C --> E[Changes help overall, but not every need]
    C --> G[E4: real site pages send no body text without JavaScript]
    G --> H[Propose a real search test]
    H --> I[E5: lock the goal on finding, using, citing and mistakes]
    I --> J{Do we know why mistakes happen?}
    J -- partly --> K[E6: one proven website mistake in saved runs, broken markdown links]
    K --> L[E9: 80 runs confirm the split, but site names reached Claude]
    L --> M[E11: GEO today to agentic search and agents, with identity]
    M --> N[E18: fill the remaining gaps, without swarms, then tell it all]
    class I,K,L,M,N new
    class E miss
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef miss fill:#fee2e2,stroke:#dc2626,color:#111
```

The goal now runs from GEO today to agents that visit websites, including who they are and what they may do. Blue marks recent steps and the current goal, and red marks results against a page change.

## Rules for this log

- Add new entries at the end. Do not delete or reword an old entry. Change only its status line.
- Add an entry for each new finding or change of direction, and for each change to an earlier entry.
- Before a new general claim, search the results for a case against it.
- This log starts on 2026-11-27. It does not contain earlier history from Study 1 or the Study 2 design.

## Checkpoints

### E1 (2026-11-27): With the question as the query, keyword search finds all needed pages in the top 5 for 6 of 8 questions

- **Came from:** start. ADR-035 requires a free search check before the pages are frozen.
- **Evidence:** measured. I ran `uv run searchbench search-check` on 60 pages and 10 questions. Of these, 8 have an answer. The first check ran on 2026-11-26. The check after the s07 and s08 wording change ran on 2026-11-27. Both give the same needed-page ranks. Frozen hash now: `588f3946607771d0`.
- **Against:** s04 and s05 miss. For s04, two needed pages have ranks 39 and 34. For s05, the three product lists have ranks 40, 41 and 42. The same two questions also miss in the top 10.
- **Limit:** one generated market, one search method and one query for each question. No model ran. The result says nothing about an agent that writes its own queries, or about live search products. The cause of the miss is a guess: BM25 may score the long list pages lower. We did not test it.
- **Status:** current.
- **ADR:** ADR-035, ADR-036.

### E2 (2026-11-27): The goal now includes visibility (found, ranked, cited) and agent cost

- **Came from:** the owner's request on 2026-11-27, after a review of what Study 1 and Study 2 can say to a client. This is a change of direction and not a finding.
- **Evidence:** none for an effect. No Study 3 code or run exists.
- **Against:** an outside survey (arXiv 2607.14035, abstract only) is cautious. It reports that no reviewed method shows a stable, long-term, cross-platform causal effect on discovery on real engines. E1 shows that our search already misses some list pages.
- **Limit:** the proposed Study 3 can speak about our own search only. Real engines stay in Study 4, which is not designed.
- **Status:** narrowed by E5 (agent cost is no longer part of the goal). The free rank test design was approved on 2026-11-27.
- **ADR:** ADR-038, ADR-039, ADR-040.

### E3 (2026-11-27): In our own search, `titles` and `answer-first` pass the rank rule, and neither helps every need

- **Came from:** E2. This is the first run of the free rank test.
- **Evidence:** measured. `uv run searchbench geo-check` at code commit `8fb49f5`, question commit `5595f80`, 20 seeds, 14,000 rows. A second run gave the same `rows.csv`. `titles` and `answer-first` won 20 of 20 seeds. `chrome`, `facts-together` and `stuffing` won 0. Non-branded questions, 3 targets: mean reciprocal rank moved from about 0.22 to 0.49 (`titles`) and 0.39 (`answer-first`). The placebo gave about 0.23. A target page was in the top 5 for about 51% of base rows, 58% with `titles` and 39% with `answer-first`. Report: `reports/s3/`.
- **Against:** checked after the results, by need. `answer-first` lowered top-5 share for price (0.59 to 0.09) and accuracy (0.40 to 0.00). `titles` lowered it for price (0.59 to 0.29) and accuracy (0.40 to 0.20). The gains come from other needs, mostly returns, shipping and support. For each target, `titles` also made 238 to 240 of 600 rows worse. The placebo alone lowered top-5 share from about 0.51 to 0.32, so added text moves ranks a lot.
- **Limit:** the 20 seeds add little evidence. In 522 of 630 target, version and question cells, the score is the same in all 20 seeds. The seeds change fact values and not page wording. So the result is about 30 questions on one page template, and "20 of 20" is not 20 independent tests. One word search (BM25), fictional pages, no model and no real search engine. "Better" counts any rank change, including a change far below the top 10. Claude wrote both the questions and the page changes, and no person checked the questions. Citation is not tested.
- **Status:** current.
- **ADR:** ADR-038, ADR-039, ADR-040.

### E4 (2026-11-27): On the owner's real portfolio, no sitemap page sends body text without JavaScript

- **Came from:** the owner's request to design Study 4 and start its "before" record.
- **Evidence:** measured. 42 of 42 sitemap pages: status 200 and 0 body words in the HTML file (`reports/s4/before/served.csv`). Portfolio ADR-047 chose this on purpose. Also measured: one WebSearch tool search for each of 32 notes returned 0 note pages (`search.csv`).
- **Against:** none found for the page result, after checking all 42. Each page does send its own title and description.
- **Limit:** one day. The search tool is not Google, Bing or an answer engine, and it ignored the site filter in 16 searches. The missing text is not shown to cause the missing search results. Index status in real engines is not checked yet.
- **Status:** current. The Study 4 design is proposed and not approved.
- **ADR:** ADR-041, ADR-042, ADR-043.

### E5 (2026-11-28): The goal is to show what makes a website easy for AI visitors to find, use and cite, and why they make mistakes

- **Came from:** E2, and the owner's review on 2026-11-28. The owner locked this wording. This is a change of direction and not a finding.
- **Goal:** "I want to show the public what a website owner can change so AI crawlers, search tools and agents can easily find, use and cite their pages. When they get things wrong, I want to show why, and which website change fixes it."
- **Evidence:** none for an effect. The source is the owner's statement. Claude wrote the final wording and the owner approved it. Agent cost from page changes is no longer part of the goal.
- **Against:** the results so far do not show why mistakes happen. In the 60-run Claude pilot all answers were correct. In the later Claude tests, site format changed some navigation but not correctness. This was checked in `docs/architecture.md` and `README.md`, not in all run files.
- **Limit:** browsing apps with their own browser, such as Muse and Hark, are not tested and not examined. Study 4 covers only search and citation on one site. Its optional agent cost check (ADR-043) is now outside the goal. The ADRs are not changed yet.
- **Status:** replaced by E11.
- **ADR:** none yet.

### E6 (2026-11-28): In 48 failed saved runs, one group of 8 has a proven website cause: markdown links that the agent's tool could not open

- **Came from:** E5. The owner asked to check the saved runs for mistakes first.
- **Evidence:** measured counts: 263 scored runs, 15 report sets, 48 failed. The grouping is Claude's reading of answers, sample raw records and ADRs, and is inferred. For the 8 `geo-l` runs, ADR-028 records a fix and 8 of 8 correct reruns. 24 failures point to the agent or its setup (stopped after the home page 14, empty reply 4, sign-in 3, working memory 2, timeout 1). For 3 page limit failures the cause is not known. 13 are expected blocks, expected sign-in limits or a scorer error. Report: `reports/failures/`.
- **Against:** the website mistake was our own test bug, with one agent and one tool. The fix changed link target and link form together. A website may also add to some agent failures, such as the 14 Qwen stops. A harness change removed Qwen failures on the same site design (12 of 12 correct), but that does not rule it out.
- **Limit:** 94 runs without a report table were not scored. No person checked the groups. No run tests finding, citing or a browsing app.
- **Status:** current.
- **ADR:** ADR-022 to ADR-028 for the source runs.

### E7 (2026-11-28): The next proposed test asks if an AI agent can get to a site's words and links, and part of its result is already expected

- **Came from:** E6 and the owner's request to plan a test for flaws 1 to 3 in `docs/website-flaws.md`. This is a proposed change of approach.
- **Evidence:** source, not measured. Anthropic's web fetch tool page (read 2026-11-28) says the tool does not support sites that JavaScript renders, and fetches only URLs that appeared earlier in the conversation. Measured earlier: in ADR-012 the tool dropped the page header, and all 6 answers were still correct.
- **Against:** the hidden shortcut (flaw 3) caused no wrong answer in ADR-012, so it cannot be tested alone as a cause of mistakes. The design moves it to pages that need JavaScript.
- **Limit:** no Study 5 code or run exists. The tool page does not address relative links.
- **Status:** current. The design was approved on 2026-11-28 for the build and the local check only.
- **ADR:** ADR-044, ADR-045, ADR-046.

### E8 (2026-11-29): In the first pass, relative links and JavaScript-only text stopped Claude's fetch tool, and full links and a visible markdown link worked

- **Came from:** E7. This is the first paid run of Study 5.
- **Evidence:** measured. 16 runs at commit `084d7af`, 1 run for each of 8 versions and 2 questions. Right answers: 2 of 2 for `text-in-html`, both absolute link versions and `text-js-md-visible`. 0 of 2 for both relative link versions (stopped at opened, `url_not_in_prior_context`), `text-js-only` and `text-js-md-head` (stopped at read). No failed run gave a made-up fact. Report: `reports/s5-first-pass/`.
- **Against:** none found in the 16 records. In E6, the relative link failure was on one link form only. These runs add the page address form.
- **Limit:** counts of 2. The ADR-046 rule needs 10, so there is no verdict. One agent and tool, tiny invented sites. Two results were expected from the tool page (JavaScript, seen addresses).
- **Status:** narrowed by E9 (the site names reached the model, so claims about its choices are not clean).
- **ADR:** ADR-044, ADR-045, ADR-046.

### E9 (2026-11-29): In 80 runs, relative links and JavaScript-only text stopped Claude's fetch tool, but the version names in the addresses changed what the model did

- **Came from:** E8. This is the full run of Study 5.
- **Evidence:** measured. 80 of 80 runs answered. All 4 ADR-046 comparisons: 10 of 10 flawed runs failed and 10 of 10 fixed runs succeeded. Saved tool text held the fact in 0 of 40 failed and 40 of 40 right runs. Both relative link forms were refused in 20 of 20 runs. No answer gave a made-up day count or address. $4.93 from token counts. Report: `reports/s5/`.
- **Against:** a design fault. Run addresses held the version name. `text-js-only` and `text-js-md-head` gave the same tool text, but the model tried a `.md` address in 1 against 10 of 10 runs, and mentioned JavaScript in 10 against 2 of 10 failed answers. 4 answers cited the address or name. In my reading, 8 of 10 `text-js-md-head` final answers also said that the site did not have the fact, which is false for a browser visitor. These comparisons were made after the results.
- **Limit:** the tool rules (unseen addresses, no JavaScript) do not depend on a name. The model's choices may, which includes following the visible link. One agent and tool, 2 questions, tiny invented sites. No person checked the reading. Two results were expected from the tool page.
- **Status:** current.
- **ADR:** ADR-044, ADR-045, ADR-046.

### E10 (2026-11-29): The next test repeats the page text versions under neutral names, and also counts answers that wrongly say the site lacks the fact

- **Came from:** E9. The owner asked for a plan.
- **Evidence:** none for a new effect. The label rules and the new question are set before the run.
- **Against:** the E9 reading that suggests this question was made after the results, with the version in view.
- **Limit:** no code or run exists. Claude labels answers from a Claude model. The label counts have no pass rule.
- **Status:** current. The design is proposed and not approved.
- **ADR:** ADR-048, ADR-049.

### E11 (2026-11-29): The goal is how websites give information to AI visitors as search turns agentic, and how they identify and authenticate them

- **Came from:** E5, and the owner's correction on 2026-11-29. It also returns to the goal that the owner stated on 2026-11-03.
- **Goal (the owner's points, in Claude's wording):** show how much GEO matters today, with normal search as the starting point. Then show what changes with agentic search, and with agents and agent swarms that visit websites to find things: how a website gives them information, and how it handles identification, authentication and related controls. GEO interceptors are one method among several.
- **Evidence:** none for an effect. The source is the owner's statements. The owner said that they bought the domain and asked for the signature checks for this goal.
- **Against:** after E5, Claude narrowed the work to website changes and tool mistakes, and left identity and sign-in out of its goal summaries.
- **Limit:** agent swarms are not tested. Real search products are not tested.
- **Status:** current.
- **ADR:** none new. Earlier identity and sign-in work is in ADR-017 to ADR-027. ADR-048 and ADR-049 are proposed and paused.

### E12 (2026-11-29): In a short search, I found no good evidence that markdown or an interceptor makes AI search pick a site, and no adopted standard that ties agent identity to user permission

- **Came from:** E11. The owner asked for an online search and a map: normal search (no new tests), AI answer search with GEO, and agentic search by one agent or many, with identity and sign-in.
- **Evidence:** source reading, not measured. Official pages from Google, OpenAI, Anthropic, the IETF working group, the MCP specification, web.dev and Cloudflare, parts of two papers, three abstracts, and press. The map and links: `story-agentic-web.md`.
- **Against:** one built-site experiment (arXiv 2607.12056) reports much higher success on an agent-ready site. It does not test search picking, and it changed many features at once. Cloudflare reports less text to read with markdown, from its own measurements.
- **Limit:** a short search. Several pages were read through a subagent, and some only as abstracts or summaries. Hark and Muse identification was not found. Not finding evidence does not prove that no effect exists.
- **Status:** current. Normal search needs no new test, by the owner's choice.
- **ADR:** none.

### E13 (2026-11-29): The first identity test observes what proof real agent products show, before we test permission rules

- **Came from:** E12. The owner chose identity and permission as the next test and asked for a plan.
- **Evidence:** none for an effect. Code read: the server checks signatures under the current working draft. It does not save enough header detail for an unknown agent.
- **Against:** a scripted test of permission rules would be free, but most of its results would follow from our own code.
- **Limit:** a visit shows one product, mode, account and day. Many agents at once are not tested.
- **Status:** current. The design was approved on 2026-11-29 for the build and the local check only.
- **ADR:** ADR-050, ADR-051, ADR-052.

### E14 (2026-11-29): Through its API fetch tool, Claude matched a published address list, sent no signature, and never received the text of the sign-in page

- **Came from:** E13. The owner asked Claude to run the first visits, with Claude as the product.
- **Evidence:** measured. 3 visits with `claude-sonnet-5-5` and `web_fetch_20260209`. All 3: level 2 (address matched), `Claude-User` name, no signature. `robots.txt` read first, no request for the disallowed page, no JavaScript run, markdown link and `llms.txt` opened. For `/members` the server answered 401 and the tool returned `url_not_accessible` with no page text. No request for the discovery address. Report: `reports/s6/`.
- **Against:** none found in the 3 visits. The address list was fetched on 2026-11-03 and not on the visit day.
- **Limit:** one product and mode, 3 visits, one day, one prompt that asks for every code. Not the Claude app and not an agent with its own browser. Two report columns mislead here (`loaded_page_parts`, `asked_markdown`).
- **Status:** current.
- **ADR:** ADR-050, ADR-051, ADR-052.

### E15 (2026-11-29): ChatGPT Work signed every request and looked like an ordinary browser by name, and it differed from Claude's API fetch tool on every other test we compared

- **Came from:** E13 and E14.
- **Evidence:** measured. 3 visits, GPT-6.2 Sol Light. 36 of 36 requests signed and verified with keys from `chatgpt.com`. Chrome-on-Linux name. Not on 3 OpenAI address lists. No `robots.txt` request, and the disallowed page was opened, in 3 of 3. JavaScript ran. Markdown links reached the server but the browser blocked them. The 401 notice was read. All codes right. The signature covers host, method and signer, not the path, and lasts one hour. Report: `reports/s6/chatgpt/`.
- **Against:** none found in the 3 visits. The replay risk is inferred from the signature fields and was not tried.
- **Limit:** one account, day and model setting. Compared with one other tool of a different kind. Other OpenAI lists not checked. Cause of the markdown block not known.
- **Status:** narrowed by E22.
- **ADR:** ADR-050, ADR-051, ADR-052.

### E16 (2026-11-29): The next proposed study is a worked example of permission rules, compared with what real tools sent us

- **Came from:** E15 and the owner's choice of permission rules.
- **Evidence:** none for a result. The expected table is written before any code.
- **Against:** most results will follow from how each rule is written. Binding a token to a key exists in a standard (DPoP), recalled and not reread. I did not search for earlier work on binding a sign-in to an agent's request signature.
- **Limit:** scripted requests only. No real agent signs in. Many agents at once are not tested.
- **Status:** current. The design is proposed and not approved.
- **ADR:** ADR-053, ADR-054, ADR-055.

### E17 (2026-11-29): Stop new tests and plans, and finish one public story from the real agent visits

- **Came from:** the owner asked whether the work was useful or going in circles, then chose to finish the story.
- **Evidence:** not a test result. The claim of the story rests on E14 and E15. Company pages were read again on 2026-11-29 through a subagent: they still say that ChatGPT Work's cloud browser signs requests, that Claude's web fetch tool does not support JavaScript sites, and that Anthropic publishes an address list and honors bot rules. The fetch tool page also names robots.txt as a reason to refuse a page.
- **Against:** large parts of the goal in E11 stay untested: GEO in AI search, an agent that finds sites by itself, crawlers and the interceptor, permission rules and agent swarms.
- **Limit:** the story covers 3 visits for each of 2 tools. The repeat visits that ADR-052 requires before publishing are not done. No person has checked the results.
- **Status:** replaced by E18.
- **ADR:** ADR-052. ADR-048, ADR-049 and ADR-053 to ADR-055 are paused and not built.

### E18 (2026-11-29): Fill the remaining gaps in the goal, without agent swarms, and then tell the full story

- **Came from:** E17. The owner saw that the short story covered too little of the goal.
- **Goal change:** agent swarms are out. Normal search, GEO in AI answer search, interceptors and crawlers, agentic search, agents on a website, signatures, sign-in and permission stay in. I read the owner's words "Normal search we need to do" as: include normal search in the work. This reading is not yet confirmed.
- **Evidence:** not a test result. The source is the owner's statement.
- **Against:** E17 and my advice to stop new tests. Questions about real search engines need public pages and weeks, and a small test may show no clear difference.
- **Limit:** no new design exists yet.
- **Status:** current.
- **ADR:** none yet. Paused ADRs stay paused until a plan names them again.

### E19 (2026-11-29): The proposed real search test uses pairs of rival invented pages on the test domain, with a pilot to see whether pages are found

- **Came from:** E18.
- **Evidence:** source reading, not measured. Through a subagent: Google's spam, dynamic rendering and recrawl pages, the IndexNow guide, Perplexity's bot page, Anthropic's address file and OpenAI's bot page.
- **Against:** the test pages could be judged as spam. New pages may not be indexed. Invented topics have no real rivals. A small test may show no clear difference.
- **Limit:** no code or pages exist.
- **Status:** current. Approved on 2026-11-29 for the pilot build and local check only. It replaces the portfolio plan (ADR-041 to ADR-043).
- **ADR:** ADR-056, ADR-057, ADR-058, ADR-059.

### E20 (2026-11-29): Claude's API fetch visits match Anthropic's API address ranges and not its crawler list

- **Came from:** E14, while checking claims for the Part 1 draft.
- **Evidence:** measured on saved visits. 21 of 21 requests inside the current outbound API ranges (page read through a subagent). 0 of 21 on `claude.com/crawling/bots.json`.
- **Against:** none found in these 21 requests. Anthropic's crawler article says its list shows that a crawler comes from Anthropic and names `Claude-User`. Whether the list should cover API fetches is not stated.
- **Limit:** one day, one mode, 3 visits. The Claude app and Anthropic's hosted browsers were not tested.
- **Status:** current. It adds to E14.
- **ADR:** ADR-052, ADR-057. **The Study 8 pilot loads only the crawler list for Anthropic, so a Claude API fetch would get the normal page there.**

### E21 (2026-11-29): Withdraw one published sentence: no fake agent with Claude's name read the protected page

- **Came from:** the check of every claim before publishing Part 1.
- **Old claim:** "A spoofer that copied Claude's name and held a valid OAuth token read the protected page" (`FINDINGS.md`, finding 5).
- **Evidence:** measured on saved logs. The sign-in test's fake runs used the name `geobench-local`, our own bot, with a throwaway key. The harness did the sign-in for a Qwen agent. 7 requests with a wrong key got the protected page, all under `geobench-local`. In `runs/requests.jsonl`, no request naming Claude got that page with status 200. The true claim: a spoofed agent with a valid token read the protected page.
- **Against:** none found. A separate real fact stays: one address used Claude's name. On 2 and 3 November its 397 requests were all for secret or settings file paths.
- **Limit:** the local request log runs to 2026-11-24.
- **Status:** current. Public copies corrected on 2026-11-30, see E23. The old sentence is withdrawn. Claude repeated it in chat, in `story-agentic-web.md` and in an earlier Part 1 draft. Both files are corrected.
- **Public pages that still show the old claim:** `FINDINGS.md` on the public GitHub repository `geo-agent-bench` (branch main), and `src/content/geo-agent-bench-overview.md` in the public portfolio repository (the live page was not checked for the text). **Neither is changed yet.** Other portfolio sentences say "a spoofed agent", which holds.
- **ADR:** ADR-023, ADR-026.

### E22 (2026-11-29): In repeat visits Claude's fetch behaved the same, and ChatGPT Work took a different path in 1 of 3

- **Came from:** E14 and E15, repeated before publishing (ADR-052).
- **Evidence:** measured. Claude 3 of 3 match. ChatGPT 2 of 3 match. The third sent one `robots.txt` request as `OAI-SearchBot` from a listed address, unsigned, and never opened the page. Report: `reports/s6-repeat/`.
- **Against:** this narrows E15's claim that the signature and ordinary browser name hold for every ChatGPT Work visit.
- **Limit:** one account, day and model setting. The cause of the different path is not known. 6 visits give no rate.
- **Status:** current.
- **ADR:** ADR-052.

### E23 (2026-11-30): Both public copies of the withdrawn sentence are corrected

- **Came from:** E21. The owner approved the correction.
- **Evidence:** measured. Commit `d20994a` (`geo-agent-bench`, `FINDINGS.md`) and commit `06be556` (portfolio, GEO overview) are on each public main branch. The portfolio deploy run succeeded. A read of 44 scripts on the live site found the new sentence once and the old sentence zero times.
- **Against:** none found in the two corrected files and the 44 scripts.
- **Limit:** Git history still holds the old sentence. Search engine copies and other caches were not checked.
- **Status:** current.
- **ADR:** ADR-023, ADR-026.

### E24 (2026-11-30): Rewrite Part 1 for business owners and AI engineers around finding, reading and permission

- **Came from:** the owner's review of the draft against E11 and E18, and the owner's audience choice. The review found the discovery and current-practice sections thin, the token-cost section outside the goal, and the test-list structure hard to follow.
- **Choice:** make `public-story-draft.md` a readable public article with method links. Use three questions: can AI find the information, can its tool read it, and can the site identify the visitor and limit access? State that the public-page pilot has no search result yet. Source-check current company practice and mark suggested permission rules as proposals.
- **Given up:** a chronological list of experiments in the main text and the token-cost finding. The latter measured reading cost, not business visibility. Do not carry forward advice to remove page clutter based on that cost test.
- **Evidence:** editorial decision, not a new test. Study 5 and Study 6 reports support access and identity claims. Google, OpenAI, Anthropic, MCP and paper links are in the draft. The real-search pilot remains open.
- **Status:** draft for owner review; not published. Review-required because public claims affect evidence and provenance. Teach-back: not required; this is an editorial rewrite, with no code, data schema, concurrency or public software interface change.
- **ADR:** no new ADR; this evolution entry is the existing decision home for the public story.

### E25 (2026-11-30): Draft Part 2 as a progress report while the real-search pilot runs

- **Came from:** the owner's request to do Part 2 after reviewing what remains to fulfill the project goal.
- **Choice:** create `public-story-part2-draft.md` from the already launched Study 8 pilot. Explain the question, paired-page design, launch observations, indexing gate and conditional full study. State plainly that discovery, indexing, ranking and citation are different outcomes and that no effect has been measured yet.
- **Given up:** a premature results article and new tests before the pilot gate. The date and result fields must be updated from observed data before publication.
- **Evidence:** `api.md` records the 2026-11-30 UTC submissions and inspections; ADR-056 to ADR-059 fix the design and decision rules. The pilot gate is 2026-12-21.
- **Status:** draft for owner review; not published. Review-required because public claims affect evidence and provenance. Teach-back: not required; this is an editorial draft, with no code, data schema, concurrency or public software interface change.
- **ADR:** no new ADR; the existing Study 8 ADRs hold the test design, and this evolution entry holds the editorial choice.

### E26 (2026-11-30): The Part 1 rewrite gets back a lost test limit and five smaller corrections

- **Came from:** a review of the E24 rewrite against the saved reports and its outside links.
- **Evidence:** measured for the address check: 21 of 21 requests of the 3 Claude repeat visits are in the Anthropic API ranges, and 0 of 21 are on the crawler list (file date 2026-10-20). So the Part 1 claim holds for all 6 Claude visits. A helper agent read the 10 outside links: 9 supported, 1 partly (the citation study, summary only).
- **Change:** Part 1 again says that the 80-run addresses showed the version name. It adds that Claude opened the Markdown files and got no sign-in notice text, that the test code did the sign-in for the fake agent, and that the shopping study calls its evidence preliminary. It adds Google's Search Console inclusion condition. It marks the causal limit of the citation study as our reading.
- **Against:** none found in the address check.
- **Limit:** no test was run again. The arXiv papers were checked by summary only. The Search Console help page behind the new link was not read.
- **Status:** current. The owner approved this version of Part 1 on 2026-11-30. The owner then approved removing its references to Part 2. Not published.
- **ADR:** ADR-045, ADR-052.

### E27 (2026-11-30): Part 2 keeps the real-search question, and the system we control is the next project

- **Came from:** the owner asked whether our own public search could replace the wait for real search engines.
- **Choice:** Part 2 still asks whether page changes or an interceptor help a business get found and cited by real search products. The system we control (our search, interceptor, identity checks and sign-in, joined end to end) is the next project. It is not part of the current one.
- **Given up:** a Part 2 result without the wait for real search engines.
- **Evidence:** owner decision, not a new test.
- **Limit:** whether the next project's article is called Part 3 is not decided. No design or code for it is approved.
- **Status:** current.
- **ADR:** no new ADR. The Study 8 ADRs still hold the Part 2 test design.

### E28 (2026-12-24): Google indexed all 8 pilot pages, so the Study 8 pilot passed its gate

- **Came from:** the ADR-058 gate (at least 4 of 8 business pages indexed by one engine by 2026-12-21) and E25.
- **Evidence:** measured. Search Console for `towns`, read on 2026-12-24, report last updated 2026-12-20: 8 indexed, 1 not indexed (reason "Soft 404"). The indexed list holds all 8 business pages. Last crawl: 2026-11-30 for 7 pages, 2026-12-02 for 1. Manual actions: "No issues detected".
- **Against:** none found for the gate. Bing was signed out, so its count is not known.
- **Limit:** indexed does not mean ranked or cited. No question was asked on any search or AI surface. The address of the Soft 404 page was not opened. Read 3 days after the gate date, from a report dated before it.
- **Status:** current.
- **ADR:** ADR-058.

### E29 (2026-12-24): ChatGPT's search crawler read no pilot page, so the full test checks the surfaces first

- **Came from:** E28 and the owner's request to plan the full test.
- **Evidence:** measured from our log up to 2026-12-21: `OAI-SearchBot` (proven by address) sent 22 requests, all for `robots.txt`. `GPTBot` did read business pages. That ChatGPT search depends on `OAI-SearchBot` is OpenAI's statement, not our test.
- **Against:** ChatGPT search may use another source for pages. No question was asked there.
- **Limit:** 3 weeks, one host, 8 pages.
- **Status:** current. ADR-060 to ADR-063 are proposed and not approved.
- **ADR:** ADR-060 to ADR-063.

### E30 (2026-12-24): Publish the results we have before any new test

- **Came from:** the owner said that the work continued without targets (after ADR-060 to ADR-063 were proposed).
- **Choice:** add findings 8 and 9 to `FINDINGS.md`, update the portfolio card and add Part 1 as a draft note. Do not run the full Study 8 test. A new test needs a named number that it will give.
- **Given up:** a measured answer on whether a page change or an interceptor gets a business picked.
- **Evidence:** owner decision to prepare the publication, not a new test.
- **Limit:** nothing is committed or deployed. The owner has not reviewed the drafts.
- **Status:** current. ADR-060 to ADR-063 are paused and not approved.
- **ADR:** none new.

### E31 (2026-12-24): Part 1 and findings 8 and 9 are published

- **Came from:** E30 and the owner's approval to publish.
- **Evidence:** measured. geo-agent-bench PR 3 and portfolio PR 22 are merged. The portfolio deploy passed. The article and the card load on the live site.
- **Against:** none found for the publication.
- **Limit:** the design docs, this log and the Study 8 weekly reports are not committed or pushed.
- **Status:** current.
- **ADR:** none.

### E32 (2026-12-24): The design records, this log and the pilot checks are public

- **Came from:** E31 and the owner's approval. It replaces the limit line of E31.
- **Evidence:** measured. geo-agent-bench PR 4 is merged. It removed no line that was on the public main branch.
- **Against:** none found.
- **Limit:** the code for Studies 2 to 8 is not on the main branch. The pilot page paths now show on a public repository page, so a later test must not count the pilot pages.
- **Status:** current.
- **ADR:** none.

## Open

- Does an agent that writes its own queries find the pages for s04 and s05?
- Does page length cause the s04 and s05 misses?
- How often does a model answer correctly when search misses a needed page?
- Does static note text change what real engines index, rank or cite (Study 4)?
- Do the E3 gains hold on pages with different wording, with questions from another writer, or with meaning-based search?
- Why do price and accuracy questions get worse with added text? The placebo suggests page length for accuracy. It is not tested.
- Does a change that raises rank also raise citation, or lower agent cost?
- Which mistakes do AI visitors make on a website, and at which step: finding, reading, navigating, answering or citing (E5)?
- Which part of the link fix mattered: the link target or the absolute form (E6)?
- Why did 3 runs use up the page limit before they reached the answer page (E6)?
- How do browsing apps with their own browser read a website (E5)?
- Does the relative link failure hold for other agents (E7, E9)?
- With neutral site names, does the model still follow a visible markdown link, and what does it say when text is missing (E9)?
- Who sent the iPhone Safari requests to the random run hosts after some runs (E8)?
- What proof do real agent products show when they visit a site (E13)?
- How can a site tell an agent how to sign in, if the tool drops the text of a 401 page (E14)?
- Can a copied ChatGPT signature pass for another page, and which sites check the one-time value (E15)?
- Why did the browser block the markdown files, and does another content type work (E15)?
