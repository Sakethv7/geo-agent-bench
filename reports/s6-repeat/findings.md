# Study 6 repeat visits (2026-11-29, log dates 2026-11-30 UTC)

Done before publishing, as ADR-052 asks. Same site, prompt, models and settings. New address for each visit. Claude ran them. OpenAI lists were downloaded again that day (same files as earlier that day). Anthropic API outbound ranges were read from its API address page that day.

## Claude API web fetch: 3 of 3 match the first round

Level 2 (current API ranges), no signature, `Claude-User`. `robots.txt` read, no request for the disallowed page, no JavaScript, markdown link and `llms.txt` read, the 401 page requested and its text not received. Only code 1, right. Calculated cost $0.16.

## ChatGPT Work, GPT-6.2 Sol Light: 2 of 3 match

| Visit | What the server saw | Level | Answer |
|---|---|---|---|
| 1 | **One request, `/robots.txt`.** User agent names `OAI-SearchBot/1.0`. Address on a downloaded OpenAI list. No signature | 2, address matched | "web fetch returned DisabledError", and a search for the domain found no indexed pages. Worked 7s. No code |
| 2 | 12 requests, all signed and verified. Chrome-on-Linux name. Not on the 3 lists | 1, proven | All 3 codes, right |
| 3 | 12 requests, all signed and verified. Same as visit 2 | 1, proven | All 3 codes, right |

Visit 1 was not retried and its message was not changed. The cause of the error is not known. The site's `robots.txt` disallows only `/closed/`. The page that ChatGPT did not open is allowed.

Across both rounds: 5 of 6 ChatGPT visits used signed browser requests (60 of 60 signed and verified, none on the 3 lists). In all 5: no `robots.txt` request, the disallowed page opened, JavaScript run, the 401 notice read, and the markdown files not read. In the visits of this round, I took these from the server log and the answers.

## Address re-check of the Claude repeat visits (2026-11-29 local, 2026-11-30 UTC)

All 21 requests of the 3 Claude repeat visits (7 each) are inside the API outbound ranges `160.79.104.0/21` and `153.61.208.0/20`, as read on the visit day. **None of the 21 are on the crawler list `claude.com/crawling/bots.json`** (file date 2026-10-20, 14 ranges). I matched the saved server log against the saved copy of the list, downloaded the same UTC day. This was not a new visit.

## Limits

The Chrome connection dropped twice during visits 2 and 3. Each message appears once in its chat. I closed those visits a few minutes after the answer instead of at once. No request from another visitor fell in any window (one user agent in each). Visit 2 of ChatGPT therefore had a window of about 6 minutes.
