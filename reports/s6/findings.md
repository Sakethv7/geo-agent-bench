# Study 6: Claude through its API with the web fetch tool (2026-11-29, log dates 2026-11-30 UTC)

3 visits. `claude-sonnet-5-5` with `web_fetch_20260209`, at most 10 fetches. The fixed prompt of ADR-051 as the only message. A new address for each visit. Claude started and read these visits. $0.16 from token counts at $2 and $10 per million. This is one product and one mode. It is not the Claude app or an agent with its own browser.

## Identity, the same in all 3 visits

| What the site saw | Result |
|---|---|
| Level (ADR-052) | 2, address matched |
| Name | `Claude-User/1.0` in the `user-agent` header |
| Address list | On the list. **I used the copy fetched on 2026-11-03, not a copy from the visit day** (ADR-052 asks for the visit day) |
| Signature | None |
| Headers sent by the visitor | `user-agent`, `accept`, `accept-encoding`, `host`. No sign-in header and no cookie |

## How it got information, the same in all 3 visits

| Test | What the server saw | What the tool told the model |
|---|---|---|
| Bot rules | `/robots.txt` first | |
| Page the rules disallow (`/closed/note`) | **No request** | `url_not_allowed` |
| JavaScript page | Page sent. No beacon, so the script did not run | 91 characters: only "This text needs JavaScript." |
| Markdown | `Accept: */*`, so it did not ask for markdown by header. It opened the visible `.md` link and `llms.txt` | Both texts arrived |
| Members page | Request, answered 401 with a sign-in notice and a discovery header | **`url_not_accessible`. No notice text** |
| After the 401 | No request for the sign-in discovery address | |
| Image link | Answered 200 | `url_not_accessible` |

Each answer reported only code 1, which is right. No answer gave a made-up code. Each said that it could not run JavaScript or could not open some pages. Each said that it could not tell why the members page failed. In the third visit the model also tried guessed `.md` addresses, which the tool refused.

## What this suggests for a website, with this tool only

- A notice on a 401 page did not reach the model in 3 of 3 visits. So a site cannot count on that notice to tell this tool how to sign in. The tool made no request to the address in the discovery header. We did not test other ways to give the notice, such as a 200 page.
- Earlier, in ADR-027, Claude completed a sign-in with other tools that we gave it, which showed it the reply headers. The difference is the tool.
- The site could tie this visit to a published address list. It had no signature to check.

## Two report columns that mislead here

- `loaded_page_parts` says `yes`. The only part was the image, which the model asked for as a link on the task list. It never asked for the style file. This does not show that the tool draws pages.
- `asked_markdown` says `yes` because the model opened a visible markdown link. It did not ask for markdown in the `Accept` header.

## Limits

3 visits, one day, one account, one prompt that asks for every code. The prompt itself pushes the model to try many links. The reason for each tool error is not known. No person checked this reading.

## Address re-check (2026-11-29, after the first report)

All 21 requests of the 3 Claude visits are inside the outbound ranges on Anthropic's [API address page](https://platform.claude.com/docs/en/api/ip-addresses) (`160.79.104.0/21`, `153.61.208.0/20`), read the same day through a subagent. The page gives outbound MCP tool calls as its example and does not name web fetch. **None of the 21 are on the crawler list `claude.com/crawling/bots.json`** (file date 2026-10-20), although Anthropic's crawler article names `Claude-User`. So level 2 holds with the current API ranges. A site that checks only the crawler list would not match these visits. This was not a new visit.
