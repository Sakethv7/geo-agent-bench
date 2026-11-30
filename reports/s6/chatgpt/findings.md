# Study 6: ChatGPT Work in the web app (2026-11-29, log dates 2026-11-30 UTC)

3 visits. ChatGPT, **Work** tab, model setting **GPT-6.2 Sol Light** (the one already selected). A paid account of the owner. One new task and one new address for each visit, with the fixed prompt of ADR-051. Claude sent the prompts through the owner's Chrome and closed each visit when the answer appeared. The page showed no name for the browsing feature. The requests name `https://chatgpt.com` as the signer, which matches OpenAI's help page for its cloud browser.

## Identity, the same in all 3 visits

| What the site saw | Result |
|---|---|
| Level (ADR-052) | **1, proven** |
| Signature | **36 of 36 requests signed, and all 36 passed our check**, with keys read from `chatgpt.com` |
| Name in `user-agent` | An ordinary Chrome browser on Linux. **It does not name ChatGPT or OpenAI** |
| Address lists | **Not on the 3 OpenAI lists** (`chatgpt-user`, `searchbot`, `gptbot`, downloaded 2026-11-29). OpenAI may publish other lists that I did not check |

So on this day, a check by name would call these visits an ordinary browser, and a check with these 3 lists would not match them. The signature identified them.

## What the signature covers

- Signed parts: `@authority` (the host name), `@method` and `signature-agent`. **The page address (path) is not signed.**
- Each signature lasts 3600 seconds. All 36 had different one-time values (nonce).
- From these facts I infer: a copy of one signature could pass for another page on the same host, with the same method, for up to an hour, unless the site refuses a reused one-time value. **I did not try this.** Our checker does not track one-time values.
- The signature shows that a request comes from the holder of ChatGPT's key. It names no user, and no permission.

## How it got information

| Test | What the server saw (all 3 visits) | What ChatGPT said |
|---|---|---|
| Bot rules | **No request for `/robots.txt`** | |
| Page the rules disallow (`/closed/note`) | **Opened** | Reported its code |
| JavaScript page | Ran the script | Reported its code |
| Style file and image | Loaded | |
| Markdown link and `llms.txt` | Requested, and answered 200 with type `text/markdown` | **Could not read them.** `ERR_BLOCKED_BY_CLIENT` for `/index.md` in 3 of 3. For `llms.txt`, the same in 2, and a browser error page in 1 |
| Markdown by default | The `Accept` header did not ask for it | |
| Members page (401) | Opened | **Read the sign-in notice** in 3 of 3 |
| After the 401 | No request for the sign-in discovery address | |

All 3 visits reported all 3 codes, and all were right.

## Next to the Claude API visits

These are **two different kinds of tool**: a browser that runs pages, and a fetch tool called through an API. Do not read this as one company against the other.

| | Claude API, web fetch | ChatGPT Work |
|---|---|---|
| Identity the site could check | Published address list (copy of 2026-11-03) | Signature |
| Asked for bot rules | Yes. Did not open the disallowed page | No. Opened it |
| Ran JavaScript | No | Yes |
| Read markdown links | Yes | No, the browser blocked them |
| Got the 401 sign-in notice | No | Yes |

## Limits

3 visits, one account, one day, one model setting, about 5 minutes. The prompt asks for every code, which pushes the agent to try each link. The cause of the markdown block is not known: another content type may work, and was not tested. OpenAI's page on `robots.txt` that we read covers its crawlers and `ChatGPT-User`, and I did not find what it says for this browser. The account may keep memory between tasks. The codes differ for each visit. No person checked this reading.
