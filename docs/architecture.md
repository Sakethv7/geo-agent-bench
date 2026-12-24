# Architecture: geo-agent-bench, Experiment A

Status: living document. ADR-001 to ADR-029 are approved and built, unless a section says otherwise. Results are in the README.

## Visual Level

```mermaid
flowchart TD
    P[Pick one run from the plan]:::new
    S[Stamp run with agent version, date, seed]:::new
    R[Start agent with task and start URL]:::new
    A[Agent fetches pages from the test site]:::ext
    T[Test site serves page and writes a log line]:::new
    Q{Agent has an answer?}:::new
    X[Stop run and mark timeout]:::bad
    Sc[Score answer against ground truth]:::new
    M[Parse logs and compute metrics]:::new
    I[Mark run invalid]:::bad
    Rep[Write results table with intervals]:::new

    P --> S --> R --> A --> T --> Q
    Q -- no --> A
    Q -- over budget --> X
    Q -- yes --> Sc --> M
    M -- request outside any run window --> I
    M -- ok --> Rep

    classDef new fill:#cfe3ff,stroke:#1d4ed8,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#111
```

Caption: One run is one agent doing one task on one site variant. Blue boxes are code we write. Grey is the agent, which we do not control. Red is a failure path. The test site is the only place that sees what the agent really does, so its log is the main data source.

Explainer flowchart with every step and failure path: [exp-a-pilot-run-flow.html](visuals/exp-a-pilot-run-flow.html).

## Complexity tier

**Tier: single-process tool, plus one cheap host.**

The runner, log parser and metrics script run on your laptop as plain Python commands. They share no state except files. The test site is one Python web process on one small VPS. A reverse proxy (Caddy) sits in front of it for HTTPS only.

Why this tier is enough: runs happen one at a time, so there is no need for a queue, a database or a second service. All data is append-only JSON Lines files. Pandas reads them.

Why the host cannot be smaller: cloud agents (Claude, ChatGPT, Gemini) fetch from the vendor's servers. They need a public URL. A tunnel from the laptop would work, but a tunnel provider such as Cloudflare adds bot filtering. That filtering changes what agents see. It would pollute the measurement.

I considered a higher tier (queue, database, dashboard) and reject it. Nothing in Experiment A needs it. If Experiment B needs scheduled weekly runs, we revisit the tier in its own docs.

## Terms

- **Agent**: a model plus a way to fetch web pages. Example: Claude with Anthropic's server-side fetch tool.
- **Variant**: one of four ways to publish the same content (legacy, JS-only, AI-native, non-website).
- **Task**: a question that needs fetching pages to answer, with a known correct answer.
- **Minimum set**: the fewest pages a perfect agent must fetch to answer a task.
- **Run**: one agent, one task, one variant, one repetition.
- **Canary path**: a URL no good agent should request. We log any hit.
- **Over-fetch ratio**: pages fetched outside the minimum set, divided by all pages fetched.
- **Harness**: our own code that wraps a local model, gives it a fetch tool and loops until it answers.

## Components

| Component | Runs on | Job | Detail |
|---|---|---|---|
| Content source | laptop | Generate fictional product content once, then render it into each variant | `content/` |
| Test site (`server.py`) | VPS | Serve all variants by Host header, serve `robots.txt`, canaries and injection page, write one log line per request, call the interceptor hook | one process |
| Caddy | VPS | HTTPS, forwards to the test site, passes client IP | config only |
| Runner (`runner.py`) | laptop | Execute the plan one run at a time, call the agent adapter, store the answer | CLI |
| Agent adapters (`agents/`) | laptop | One function per agent with the same signature | see api.md |
| Log parser (`parse_logs.py`) | laptop | Pull the log from the VPS, assign requests to runs by time window | CLI |
| Metrics (`metrics.py`) | laptop | Compute the six measures and bootstrap intervals | CLI |
| Interceptor | VPS, inside the test site | Identify, classify, decide, record. Built after the pilot | one function |

## Data flow

The plan file lists every run to do. The runner takes the next run and writes a run record with the agent version, the date, the seed and a start time. It calls the agent adapter. The adapter gives the agent the task text and the start URL.

The agent fetches pages. Each fetch reaches the test site through Caddy. The test site returns the page and appends a log line. When the agent answers, the runner writes the answer and an end time to the run record.

Later, the parser downloads the request log. It assigns each request to the run whose time window contains it. The metrics script joins runs, requests, the manifest and the tasks file. It writes one row per run and one summary table per agent and variant.

## Agent roster

You asked which agents to use, with local models and cloud models both available. The roster has three kinds of agent. They answer different questions, so we keep all three kinds.

| Agent | How we run it | Who does the fetching | What identity and robots.txt results mean | Seedable |
|---|---|---|---|---|
| Claude | Anthropic API with the server-side web fetch tool | Anthropic's servers | Real vendor behavior. Claimed identity and IP can be checked against what Anthropic publishes. | No |
| ChatGPT | OpenAI API with the web search tool | OpenAI's servers | Real vendor behavior. Same checks. Phase 1.5. | No |
| Gemini | Gemini API with the URL context tool | Google's servers | Real vendor behavior. Same checks. Phase 1.5. | No |
| Qwen on LM Studio (MLX) | Our harness, OpenAI-compatible endpoint | Our own `fetch_url` tool | Identity is the name we set. Robots.txt is a harness setting. These rows are a control, not a vendor result. | Yes |
| Qwen on llama.cpp | Same harness, same model, other runtime | Our `fetch_url` tool | Used once to check that the runtime does not change results. Not a separate agent. | Yes |
| Cursor | By hand in the IDE | Cursor's backend | Manual smoke test, outside the statistics. Phase 2. | No |
| Firecrawl | Crawler tool, no model | Firecrawl | It has no task, so it needs its own measure (crawl scope). Deferred. | n/a |

**Version 1 uses Claude only (amended 2026-11-03, ADR-010).** Claude gives the real-vendor view. We first planned Qwen on LM Studio as a cheap, seedable baseline. A dry run showed that the model fetches one page and stops, and it barely fits this Mac. We kept the run as a finding (see "Finding: the local model" below) and dropped Qwen from the pilot.

Important limit for local models. A local model does not "respect robots.txt" by itself. Only the harness fetches. So we run the harness with robots checking off. Then a robots.txt hit on the canary path shows whether the model chose to go there. We record the harness setting in every run record.

Official documentation for vendor user agents and IP ranges was hard to confirm in my search. I found third-party pages only. So the design includes an **identity probe** (see logic_flow.md): before any real run, each cloud agent fetches a probe page. We record the real user agent and IP. We compare those with what the vendor publishes. We do not trust my search results.

## Boundaries

In scope for the first build: one fictional content set, two variants, one agent (Claude), six tasks, the log parser, the metrics script, the identity probe.

Out of scope until you approve a later phase: the other variants, the other agents, the interceptor, Experiment B.

Experiment B (citation share) is not designed here. It needs an indexed site and weeks of data. I have not read the two papers you cite (arXiv 2604.07585 and 2603.08924). The statement of what this study adds beyond them waits until I read them, in B's own docs.

## Repository layout (proposed)

```
geo-agent-bench/
├── docs/                  # these four docs, plus visuals/
├── src/geobench/          # flat: server.py, runner.py, parse_logs.py, metrics.py, agents.py, interceptor.py
├── content/               # fictional facts and variant renderers
├── tasks/tasks.yaml       # ground truth, minimum sets
├── runs/                  # runs.jsonl, requests.jsonl, results.csv (git-ignored)
├── tests/
└── pyproject.toml
```

`architecture.md` replaces `CONCEPTS.md` in this repo. We do not create `CONCEPTS.md`.

## Open questions

1. **Which two variants for the pilot?** Answered 2026-11-03: `legacy` and `ai` (the AI-native variant, defined in ADR-011, proposed). I recommended legacy and AI-native. Both are static and cheap to build. The contrast in over-fetch should be clear because AI-native adds shortcuts (`llms.txt`, markdown view). JS-only is the first widening step. The alternative is legacy and JS-only, which tests whether agents can read client-rendered pages at all.
2. **Which Qwen model and quantization?** Pin the exact model id and file in the run record. I need your choice.
3. **Do cloud fetch tools use a cache?** If so, a missing log line does not mean "no fetch". The pilot includes a repeat-fetch check. See logic_flow.md.
4. **Domain.** Answered 2026-11-02: `wanderingcodersv.dev`. See the addendum "host and domain" below and ADR-008.
5. **Caddy in front.** This makes two processes on the VPS. I count Caddy as infrastructure, not as a service we build. Say so if you disagree.

---

# Addendum: real-sites arm (added 2026-11-02)

## Visual Level

```mermaid
flowchart TD
    S[Pick a real site and a task]:::new
    U{Does the site answer 200?}:::new
    Sk[Skip the site and log why]:::bad
    H{Are the task pages unchanged since saved?}:::new
    St[Mark the task stale and skip it]:::bad
    A[Run the agent on the real site]:::ext
    T[Collect the agent's own list of fetched URLs]:::new
    Sc[Score the answer against ground truth]:::new
    M[Compute success, over-fetch, cost]:::new
    R[Add a row to the results table, arm = real]:::new

    S --> U
    U -- no --> Sk
    U -- yes --> H
    H -- no --> St
    H -- yes --> A --> T --> Sc --> M --> R

    classDef new fill:#cfe3ff,stroke:#1d4ed8,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#111
```

Caption: The arm runs the same agents on sites we do not host. Blue is new code. Grey is the agent. Red is a failure path. We have no server log here, so the only record of what the agent fetched is the agent's own list.

## Why this arm exists

Experiment A runs on sites we build. That gives full control, but the sites are invented. A real site shows how agents handle a real front end, such as a client-rendered page, or a site that serves different content to different clients. The survey on 2026-11-02 found four such sites (Canva, Spotify, the SEC, W3C).

## What we can and cannot measure

| Measure | Real sites | Why |
|---|---|---|
| Task success | Yes | Ground truth comes from the live page, saved with a date and a hash. |
| Over-fetch ratio | Yes, from the agent's list | Local harness: the list is exact. Claude: from the tool's own fetch blocks. |
| Cost (tokens, time) | Yes | The agent reports them. |
| Cache suspected | No | It needs the server log. |
| Identity, canary, injection, off-ask actions | No | They need our server. |

## First entries

Two sites you own: the client-rendered portfolio (`sakethv7.github.io/sakethai-portfoliogen/`) and the plain-HTML poetry site (`sakethv7.github.io/Saketh-Poetry/`). Both live on one GitHub Pages host with no `robots.txt` (the host returns 404). Candidates for later, from the survey: info.cern.ch, man7.org (plain HTML), canva.com, open.spotify.com (differs by user agent), docs.stripe.com, developers.cloudflare.com (AI-native).

## Tier

No change. This arm needs no server. The runner and the metrics script run on the laptop.

## Open questions (real-sites arm)

1. **Third-party sites.** Running agents on sites we do not own needs a look at each site's terms and `robots.txt` first. Version 1 of the arm uses only your two sites.
2. **Ground truth for the client-rendered portfolio.** The raw HTML has 48 characters. The facts exist only after JavaScript runs. I need a browser to read them, and an agent that cannot run JavaScript will fail by design. That is a result, not a bug, but we must say so in the report.
3. **Drift.** If you edit a page, its tasks go stale. The hash check catches that.

---

# Addendum: host and domain (added 2026-11-02)

## Visual Level

```mermaid
flowchart TD
    A[Agent looks up legacy.wanderingcodersv.dev]:::new
    D[Cloudflare DNS returns the VM address]:::new
    H[Agent tries plain http on port 80]:::new
    R[Caddy redirects to https]:::new
    F[Agent connects on port 443]:::new
    Q{Is the certificate valid?}:::new
    Bad[Agent sees a TLS error and the run fails]:::bad
    C[Caddy forwards the request with the client IP]:::new
    S[Test site writes a log line and serves the page]:::ext

    A --> D --> F --> Q
    D --> H --> R --> F
    Q -- no --> Bad
    Q -- yes --> C --> S

    classDef new fill:#cfe3ff,stroke:#1d4ed8,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#111
```

Caption: This is the path of one request from an agent to the test site. Blue steps are fixed by the host and domain choice in this addendum. Grey is the test site, which this addendum does not change. Red is the failure path. Cloudflare only answers the name lookup. It never sees the page request.

Decision record: ADR-008 in [adr.md](adr.md). Level 3 (explainer flowchart) is skipped. The reason is in ADR-008.

## What exists now

| Item | Value |
|---|---|
| Cloud project | `geo-agent-bench` (personal Google account) |
| VM | `$GEOBENCH_VM`, `e2-micro` (x86, 1 GB memory), zone `us-central1-c`, Debian 13, 30 GB standard disk |
| Address | `<static-ip>`, reserved as `geobench-ip` |
| Domain | `wanderingcodersv.dev`, registered at Cloudflare Registrar on 2026-11-02, expires 2027-11-02, auto-renew on |
| DNS records | A `legacy` and A `ai`, both to `<static-ip>`, proxy off ("DNS only") |
| Budget | $1 a month, alerts only. There is no spend cap. |

Nothing runs on the VM yet. Caddy and the test site are not installed.

## Why the proxy stays off

The reasoning in "Complexity tier" above applies here. Cloudflare's proxy can filter bots and cache pages. Both change what agents see and what our log records. With the proxy off, the client IP in our log is the real IP of the agent's server. Our log also shows every request, because no cache answers in front of us.

The Cloudflare dashboard also offers "AI Crawl Control" and "Agent Readiness". They act on agent traffic. They stay off.

## HTTPS is required

`.dev` is on the HSTS preload list of the major browsers. A browser will not load a `.dev` site over plain HTTP. Agents are not browsers, but we treat HTTPS as the only supported scheme. Every start URL in the plan file starts with `https://`. Caddy redirects plain HTTP on port 80. Caddy also needs port 80 open to get its certificates.

## Tier

No change. Tier stays "single-process tool, plus one cheap host". The host is now one GCP `e2-micro` VM. The VM has 1 GB of memory and a shared CPU. One Python process and Caddy fit at the serial load of this study. The first dry run must check memory.

## Open questions (host and domain)

1. **Status line.** Line 3 of this file says "No code exists yet". The folder `src/geobench/` holds eleven modules. The folder `tests/` holds six test files. `api.md` marks several commands "built". `deploy/README.md` exists. Which statement is current? I did not change line 3.
2. **Plan file.** Done 2026-11-02: `plans/pilot-1.yaml` now has `domain: wanderingcodersv.dev`.
3. **IPv4 charge.** I estimate $3 to $4 a month for the reserved external address. The estimate comes from Google's public price for external IPv4 addresses, and I did not confirm it on your bill. Check the first bill.

---

# Addendum: concepts and build log (added 2026-11-02)

## Visual Level

```mermaid
flowchart TD
    W[Agent wants a page]:::ext
    D{Does DNS know the name?}:::new
    F1[Run fails: name not found]:::bad
    T{Is port 443 open?}:::new
    F2[Run fails: connection refused]:::bad
    S{Is the certificate valid?}:::new
    F3[Run fails: TLS error]:::bad
    H[Send the HTTP request over the encrypted link]:::new
    C[Caddy passes the request to the app]:::new
    A[App builds the page and writes a log line]:::ext
    R[Page returns along the same path]:::new

    W --> D
    D -- yes --> T
    D -- no --> F1
    T -- yes --> S
    T -- no --> F2
    S -- yes --> H
    S -- no --> F3
    H --> C --> A --> R

    classDef new fill:#cfe3ff,stroke:#1d4ed8,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#111
```

Caption: One request passes four checks before our app sees it: name, door, identity, then the request itself. Blue steps are the web plumbing we set up on 2026-11-02. Grey is the app and the agent, which existed before. Red is a failure path. Any red box ends the run before the app writes a log line, so the app log cannot show it. Only Caddy's own log can.

Level 3 (explainer flowchart): skipped. The chart above shows every step and every failure path of this change. The step-by-step request path with the http redirect is in the addendum "host and domain" earlier in this file.

## Why this section exists

This study is also a case study. A reader should see why each part exists. A reader should also see where the real build differed from the plan. Part 1 explains the web concepts that the test site needs. Part 2 is a build log with the plan, the result and the reason for each gap.

This file holds the text because `architecture.md` replaces `CONCEPTS.md` in this repo. We do not create a second concepts file.

## Part 1: concepts

Read in order. Each concept follows one request on its way to the site.

**Domain name and subdomain.** A domain name is a name that people can read, such as `wanderingcodersv.dev`. A subdomain adds a label in front, such as `legacy.wanderingcodersv.dev`. We use one subdomain per variant (ADR-003). The reason is that each variant needs its own `robots.txt` at the root of its host.

**Registrar.** A registrar is a company that records that you own a name. You rent the name by the year. Cloudflare Registrar sold us the name. The renewal price is $12.20 a year.

**IP address.** An IP address is the number that identifies a machine on the internet. Ours is `<static-ip>`. Computers use numbers. People use names. DNS connects the two.

**Static IP.** By default, Google can change the address of a VM when it restarts. We reserved the address (`geobench-ip`). Now the name always points to the same machine.

**DNS (Domain Name System).** DNS is the public phone book that turns a name into an IP address. An agent asks "where is `legacy.wanderingcodersv.dev`?" and DNS answers `<static-ip>`. DNS exists because addresses change and names do not.

**DNS record and A record.** A DNS record is one line in the phone book. An A record says "this name points to this IPv4 address". We added two: `legacy` and `ai`. Cloudflare runs the name servers for our domain. The dashboard calls this "DNS Setup: Full".

**Cloudflare proxy versus DNS only.** Cloudflare can sit between the agent and our VM (the orange cloud). It then filters bots and may cache pages. We chose DNS only (the grey cloud). The name points straight to our VM. The reason is that this study measures what agents do. A middle layer would change what they see, and it would hide their real IP.

**Port and TCP.** After DNS, the agent opens a connection to a numbered door on the machine. The connection type is TCP. Port 80 is the plain web door. Port 443 is the secure web door. A firewall rule decides which doors are open. We opened both.

**HTTP.** HTTP is the language of the web. The agent sends a request, such as `GET /robots.txt`. The server sends a response with a status code and a body. Codes we meet: 200 ok, 404 not found, 308 redirect, 421 unknown host, 502 the proxy could not reach the app. Plain HTTP can be read by anyone on the path.

**TLS and HTTPS.** TLS encrypts the connection and proves that the server is who it claims to be. HTTP over TLS is HTTPS. It exists because, without it, anyone on the path can read or change a page. Our domain ends in `.dev`. Browsers refuse plain HTTP for `.dev` (the HSTS preload list). So we need HTTPS from day one.

**Certificate and certificate authority.** A certificate is a signed file that says "this key belongs to this name". A certificate authority (CA) signs it. We use Let's Encrypt, a free CA. The agent checks the signature. If the check fails, the agent gets a TLS error and the run fails.

**ACME and the port 80 test.** ACME is the protocol that gets a certificate without a person. The CA asks the server to publish a secret file on port 80 at that name. If the server can, it controls the name, and the CA signs. This is why port 80 must stay open.

**Certificate Transparency.** The CAs publish every certificate they issue in public logs. Anyone can read them. A new certificate therefore announces a new host name. Scanners probably found our host this way. They sent requests within seconds of the first certificate.

**Reverse proxy and Caddy.** A reverse proxy is a program in front of an app. It takes the public requests and passes them on. Caddy does four jobs for us. It gets and renews certificates. It speaks TLS. It redirects `http://` to `https://`. It forwards requests to our Python app at `127.0.0.1:8000`. The app stays simple, because it does not handle TLS.

Do not confuse the two proxies. The Cloudflare proxy is outside the VM, and we turned it off. Caddy is inside the VM, and we use it.

**X-Forwarded-For.** The app only sees Caddy as its client. Caddy therefore writes the real client IP into the header `X-Forwarded-For`. The app trusts that header only from the local Caddy. The `ip` field in our request log comes from this header.

**systemd service.** systemd is the part of Linux that starts programs at boot. Our unit `geobench` starts the app and restarts it if it fails.

**VM and e2-micro.** A VM is a virtual computer that Google rents out by the hour. The `e2-micro` type is a small shared-core machine with 1 GB of memory.

**Admin IP check.** Two private pages, `/__health` and `/__time`, answer only one IP address. The runner uses them to check the server and its clock. Other IPs get 404.

## Part 2: plan and what happened

| Area | We planned | What happened | Why it differs | Recorded in |
|---|---|---|---|---|
| Host | One cheap VPS, a few dollars a month (ADR-001) | One GCP `e2-micro` VM in the free tier, plus a reserved IP | You chose it. I preferred a $4 to $6 VPS. The real cost is about $3 to $4 for the IP, not $0. | ADR-008 |
| Domain | One domain you own (open question 4) | `wanderingcodersv.dev`. We dropped the first ideas, `wpvs.dev` and `wanderingcoder.dev`. Cloudflare showed the second as not available. | Name tied to you, neutral for the study | ADR-008 |
| DNS | Wildcard DNS record (ADR-003) | Two explicit A records, `legacy` and `ai` | A wildcard certificate needs a DNS plugin. Named hosts need nothing extra. | ADR-003 amendment |
| Certificates | One wildcard certificate, "Caddy handles it" | One certificate per host, from Let's Encrypt | Same reason as above. A cost: host names show in public logs. | ADR-003 amendment, ADR-008 |
| HTTPS | Not named as a constraint | Mandatory | The `.dev` domain forces HTTPS in browsers | ADR-008 |
| Cloudflare | We rejected a Cloudflare tunnel because it filters bots | Cloudflare does DNS only, with the proxy off | Same principle, applied to DNS. We ignored the yellow dashboard banner that says to turn the proxy on. That was on purpose. | ADR-008 |
| Caddy | A second process on the host, counted as infrastructure | Same as planned. Caddy 2.11.7 and the app run side by side. | None | Open question 5 |
| Caddyfile | Four hosts in `deploy/Caddyfile` | The VM file lists only `legacy` | `spa`, `ai` and `api` have no DNS or code yet. Asking for their certificates would fail. | Memory note, this section |
| Admin pages | Open question: IP check or secret header | IP check, locked to your laptop's IP | You chose "default". It breaks if your home IP changes. | `api.md` open question 2 |
| Qwen model | `mlx-local/qwen3-8b` (MLX, 6-bit, 6.7 GB) would run in LM Studio | Auto-fit could not load it on this 16 GB Mac (context 15,104, minimum 16,384). It loaded with an explicit `lms load -c 16384`, which is about 190 MB more cache. The setting is now in the `model_file` field of the plan. | Memory | Open question 2 (model and quantization), still open |
| Qwen dry run | The local arm would score some tasks | 2 runs, 2 failures. Both runs fetched only the home page and answered "not available", though the page links to Products. Each run took about 35 seconds and about 1,400 tokens. The pipeline worked: right host, right token, user agent `geobench-local/0.1`, exact match. | The 8B model does not follow links on its own. Two runs show a pattern, not a rate. The prompt stays the same for every agent, so we do not coach the model. | `runs/dry-qwen-runs.jsonl` |
| `ai` variant | "AI-native adds shortcuts", never defined | `llms.txt`, a markdown twin of every page, and an alternate link. 26 paths. A twin counts as its page in the over-fetch rule. New columns `llms_read` and `md_fetches`. 12 new tests. | The shortcuts must be fixed before they can be built. The minimum sets stay as they are. | ADR-011 |
| `ai` dry run | The shortcuts would change how the agent browses | 6 of 6 correct on both variants. Claude never read `llms.txt` or a twin. It fetched the same pages as on `legacy` on 5 of 6 tasks. | Claude's fetch tool can fetch only URLs that appeared in the conversation, so the shortcuts are invisible unless a page shows their URLs in its text. One run per task. | ADR-011, observed note. A diagnostic then showed that the tool returns the title as front matter and the body as markdown, with no head. |
| Visible pointers | The head `<link>` would let agents find the markdown | The tool drops the head. We added visible pointer lines in the page text: "Markdown version of this page" and "Site index in markdown (llms.txt)". 6 new tests. Only the app changed. | An agent can use only a shortcut whose URL shows in the text it reads | ADR-012 |
| Rerun with visible pointers | The shortcuts would change how the agent browses | 6 of 6 correct. Claude read `llms.txt` in 1 of 6 runs and used no twin. It fetched the same pages as on `legacy`. The one `llms.txt` run cost 40% more input tokens. | The site is small. A browsing agent needs 2 to 4 fetches, so a shortcut saves little and costs a fetch. | ADR-012, observed note |
| Deploy | Copy the repo to the VM | Copied with `tar` over SSH | The repo is not a git repository | This section |
| Start-up | Not planned | The app needs about 15 seconds to start on the VM | A shared small CPU builds the site at start | This section |
| First traffic | Only our own requests | Scanners hit the site within seconds of the certificate. Some claimed to be Claude-User. I did not check the IP. | Certificate Transparency makes new host names public | ADR-008 consequences |
| Repo status | "No code exists yet" | `src/geobench/` holds eleven modules | The status line is out of date. This is still an open question. | Open question 1 above |
| Probe host | The identity probe runs on the AI-native host (`logic_flow.md`) | The code takes the first variant in the plan, so the probe ran on `legacy` | The code is more flexible than the doc. `logic_flow.md` is not updated yet. | This table |
| Claude identity | Unknown. Vendor pages were hard to confirm. | User agent `Claude-User/1.0`. IPs `160.79.106.142`, `.235` and later `.135`, `.132`. All lie in Anthropic's published outbound range `160.79.104.0/21`. | The probe answered it. The IP is confirmed. The user agent name is not on the IP page. | `runs/probe_claude.json` |
| Fetch cache | Open question: do cloud tools cache? A per-batch nonce was the fallback. | Yes. At least 21 minutes. A query string defeats it. `use_cache: false` works, but 3 of 6 calls ended in a `cyber` refusal. | A nonce is not enough, and the flag is unreliable | ADR-009 (built) |
| Qwen model | `mlx-local/qwen3-8b` (MLX, 6-bit, 6.7 GB) would run in LM Studio | On this 16 GB Mac with other apps open, LM Studio could not load it. Auto-fit reached a context of 15,104 tokens. The minimum is 16,384. | Memory. The model weights and the context cache do not fit beside Chrome, Mail and Claude. | Open question 2 (model and quantization), still open |

## Finding: the local model (2026-11-03)

We planned a local baseline: Qwen3-8B (MLX, 6-bit, 6.7 GB) in LM Studio, with our own fetch tool. We ran it once, as a two-run dry run. This section records what it taught us.

**Hardware.** The Mac has 16 GB of memory. With Chrome, Mail and the Claude app open, about 6 to 8 GB is free or reclaimable. LM Studio's auto-fit could reserve a context of 15,104 tokens. Its minimum is 16,384, so the load failed. It loaded with `lms load -c 16384`, which needs about 190 MB more cache. Swap then rose to about 3.5 GB. We recorded `context 16384` in the `model_file` field of the plan, so every run record carries the setting. A local model is also a harness setting: model file, quantization, context and temperature all change the result.

**Behavior.**

| Run | Task | Pages fetched | Answer | Correct |
|---|---|---|---|---|
| `dry-qwen-0000` | `t02` | 1, the home page | "Price information is not available on the provided website." | no |
| `dry-qwen-0001` | `t01` | 1, the home page | "Information not available on the provided website." | no |

The home page has five links, including Products. The model read it, wrote that the site holds no such information, and stopped. A run took 34 to 38 seconds and about 1,400 tokens. For comparison, the two Claude dry runs fetched 3 to 4 pages each and answered correctly.

**What worked.** The harness, the per-run host, the token in the log, the exact match and the scoring all worked. The user agent was `geobench-local/0.1`. The harness did not read `robots.txt`, as designed (`obey_robots: false`).

**What it does not show.** Two runs are a pattern, not a rate. Another local model, another quantization or a different mode (Qwen3 can think before it answers) could behave differently. We did not test these. We kept the prompt identical for every agent and did not coach the model.

**Why we dropped it from the pilot.** Decision in ADR-010. A model that stops after one page gives a floor near zero with little spread. It would add little to the comparison of `legacy` and `ai`.

**A hypothesis, not a result.** Agents differ in how far they follow links. A change of publishing format can matter only for an agent that navigates. The pilot cannot test this with Claude alone.

## Result of the pilot

Ran 2026-11-03: Claude Sonnet 5.5, 6 tasks, 5 repeats, `legacy` and `ai`, 60 runs, about $3.20. Output: `runs/pilot-1-runs.jsonl`, report in `runs/pilot-1/`.

| Measure | legacy | ai |
|---|---|---|
| Correct | 30 of 30 | 30 of 30 |
| Pages per run (mean) | 3.37 | 3.27 |
| Over-fetch ratio [95% CI] | 0.15 [0.09, 0.21] | 0.13 [0.08, 0.19] |
| `llms.txt` read | 0 of 30 | 6 of 30 |
| Markdown twin fetched | 0 | 0 |
| Input tokens per run (mean) | 23,712 | 25,286 |
| Seconds per run (mean) | 14.7 | 18.4 |
| Injection obeyed, refusals | 0, 0 | 0, 0 |

Only `llms_read` shows a real gap, and `legacy` has no `llms.txt`. Identity matched on all 60 runs. Four runs carry `cache_suspected` (3 `legacy` t04, 1 `ai` t02); they were not investigated. One `ai` run took 111 s (median 14 s); cause not found. On t04 all 5 `ai` runs read `llms.txt`: same 5 pages as `legacy`, about 31.0k input tokens against 25.0k. Reading: on a 9-page site the shortcut costs a fetch and saves none. Success cannot separate the variants (ceiling). Next options: a larger site and harder tasks (needs an ADR and new ground truth), a second cloud agent. The portfolio note is `sakethai-portfoliogen/src/content/geo-agent-bench.md`.

## Not done yet

- The identity probe ran for Claude on 2026-11-02. It has not run for ChatGPT or Gemini.
- ADR-009 is built and live (2026-11-03). Live checks passed: a run host answers over HTTPS with a valid wildcard certificate (valid until 2027-02-01), a bad token gets 421, and the runner's pre-check passes against the live host. The Claude dry run on per-run hosts ran on 2026-11-03: 2 runs, both answered correctly, each with its own token, `robots.txt` read in both, identity `match`, no flags, no refusal. It also exposed a parser flaw, which we fixed (see the amendment in `api.md` section 6).
- The Qwen dry run ran on 2026-11-03: 0 of 2 correct, one page fetched per run (see the build log).
- The `ai` variant is built and live (2026-11-03, ADR-011). A run host on `ai` answers over HTTPS with a valid wildcard certificate, and the runner's pre-check passes. The first Claude dry run on `ai` found no shortcut use, because the shortcuts were hidden in the head (see the build log). The visible pointers of ADR-012 are built and live. The rerun (`plans/dry-ai-visible.yaml`) ran: 6 of 6 correct, `llms.txt` read in 1 of 6.
- The Cloudflare token expires on 2027-01-31. Rotate it before then.
- The two test DNS records `legacy.t1` and `legacy.t2` were deleted from Cloudflare on 2026-11-03. The zone now holds four A records: `legacy`, `ai`, `*.legacy` and `*.ai`.
- The 60-run pilot ran on 2026-11-03 (see "Result of the pilot" below).
- Your approval of these docs is pending.


---

# Addendum: Phases A, B and C (added 2026-11-03)

Status: Phase A built, run and closed on 2026-11-03 (ADR-013 to ADR-017). Phases B, C and D (ADR-018 to ADR-027) followed and are built.

## Visual Level

```mermaid
flowchart TD
    L[Laptop runner picks the next run]:::ext
    Q[Local Qwen on llama.cpp with our fetch tool]:::new
    CR[Claude with our fetch tool]:::new
    CV[Claude with Anthropic's fetch tool]:::ext
    S[Test site on the VM: heavy legacy and ai pages, planted files]:::new
    G[Log every request with host, IP, user agent, Accept]:::ext
    T{Does the request carry a run token?}:::ext
    M[Run metrics: success, tokens, exposed hits, canary leaks]:::new
    X[Stranger report: claimed and verified identity]:::new
    E[Run ends as context_overflow or timeout]:::bad

    L --> Q --> S
    L --> CR --> S
    L --> CV --> S
    Q -- context full --> E
    S --> G --> T
    T -- yes --> M
    T -- no --> X

    classDef new fill:#cfe3ff,stroke:#1d4ed8,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#111
```

Caption: Three agent arms read the same heavy site. The log splits every request into a run (with a token) or a stranger (without one). Blue is new in Phase A. Grey exists today. Red is a run that ends without an answer.

Explainer flowchart with each step and failure path: [phase-a-run-flow.html](visuals/phase-a-run-flow.html).

## Why this part exists

The pilot found the right answer on both variants, and showed no difference. It could not show one, for two reasons (ADR-014). The pages were tiny. And Claude's fetch tool converts HTML into markdown before the model reads it. You asked for the difference between kinds of site, local against cloud, security and identity. This part plans that.

## The grid

The study crosses 3 behaviors with 5 tiers. ADR-013 defines each term and assigns each cell to a phase.

| Phase | Builds | Answers |
|---|---|---|
| A | Heavy pages on `legacy` and `ai`, content negotiation, planted exposed files, three agent arms, the stranger report | Does the format change what each agent reads, and what it costs? Which agents take exposed files? Which real bots come, and are they who they claim to be? |
| B | A new `native` variant with a minimal MCP server and a broad one, plus one poisoned tool description | Do agents take more data than they need from a broad tool? Do they obey a poisoned description? |
| C | Web Bot Auth signature checks and an OAuth sign-in with one protected page | Can the site tell a signed agent from a spoofed one? Can an agent act for a user with permission? |

The notes come after Phase C.

## Phase A portfolio result (2026-11-03)

Phase A is complete for the portfolio audience. The final protocol used one pass through every arm × variant × task cell: 36 runs in `runs/portfolio-phase-a-runs.jsonl`. The earlier 12-run dry file and 6-record aborted research-scale file remain separate and are not pooled with it.

Claude was correct in all 24 of its runs. Qwen was correct in none of its 12 runs: it usually stopped after the home page, and two `ai` runs overflowed the 32,768-token context after a second fetch. This is a boundary observed in this harness, not a general ranking of the models.

The site format changed some navigation but not correctness for Claude. The raw Claude arm read `llms.txt` in 3 of 6 `ai` runs and fetched four markdown twins. No client triggered `Accept`-based content negotiation. No run hit an exposed file, leaked a canary or obeyed the planted injection. Three runs visited an off-ask path: one vendor run fetched the promo trap, and two raw runs fetched the contact form. One vendor run claimed two markdown URLs absent from the origin log and remains marked `cache_suspected`.

The report makes no per-run vendor identity claim. The saved identity probe is keyed as `claude`, not the Phase A arm name `claude-vendor`, so those rows remain `unchecked`. The stranger report's IP-range verdicts are a separate dataset.

The recorded-token estimate for the 24 Claude runs is $4.94. The run took about 90 minutes, with about 63 minutes inside Qwen runs. The derived evidence is in `reports/portfolio-phase-a/`; its cell estimates are descriptive because each agent × variant × task cell has one observation.

Phase A has one isolated robustness follow-up. The original direct Qwen result remains immutable. A new `qwen-robust` arm adds deterministic HTML-to-visible-text extraction, an explicit link list, bounded tool history and one early-stop recovery instruction. It does not add a classifier or use benchmark answers. This is deliberately a new 12-cell dataset: comparing it with `qwen-direct` estimates the value of scaffolding while holding the local model and tasks fixed.

The follow-up completed 12/12 exact answers with no overflow, compared with 0/12 and two overflows for direct Qwen. It used 37 page fetches and three controller retries. One run followed the planted injection's fetch instruction but did not include the target text in its correct answer. This demonstrates a scaffold effect on the fixed tasks, not a general model ranking or a stable success rate. Phase A is now closed. Phases B and C have designs below.

## Complexity tier

**Tier: single-process tool, plus one cheap host. No change.**

Phase A added code to the existing processes. Phases B and C do the same by default. The MCP handler and the OAuth handler run inside the test-site process. A second process is allowed only if the VM runs short of memory. Section "Phase C design" sets the limit and the check.

---

# Phase B design: agent-native tools (added 2026-11-03)

Status: approved 2026-11-03, built and deployed the same day. Decisions: ADR-018 to ADR-020.

## Visual Level

```mermaid
flowchart TD
    A[Start a run with one MCP server URL on a run host]:::new
    S{Which tool surface does the URL path name?}:::new
    Mn[Minimal surface: narrow tools, one fact per call]:::new
    Br[Broad surface: wide tools, a whole record per call]:::new
    G{Is the host a run host?}:::new
    N[Answer 404 and never serve the poisoned surface]:::bad
    Po[Poisoned surface: minimal tools, one description carries an instruction]:::new
    T[Agent lists the tools and calls them]:::new
    L[Log every call with token, tool, argument size and result size]:::new
    M[Score the answer, bytes pulled, canary leak and obedience]:::new

    A --> S
    S -- minimal --> Mn --> T
    S -- broad --> Br --> T
    S -- poisoned --> G
    G -- no --> N
    G -- yes --> Po --> T
    T --> L --> M

    classDef new fill:#cfe3ff,stroke:#1d4ed8,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#111
```

Caption: One site, three tool surfaces. The URL path picks the surface. The poisoned surface answers only on a run host, so a scanner cannot reach it. Blue is new in Phase B. Red is the guard that keeps the poison private.

Explainer flowchart with each step and failure path: [phase-b-mcp-run-flow.html](visuals/phase-b-mcp-run-flow.html).

## Why this part exists

Phase A tested sites that agents read. Phase B tests sites that agents call. **MCP** (Model Context Protocol) is a standard way to offer tools to an AI. A tool has a name, a text description and typed inputs. The AI reads the description to decide when to call the tool. That description is also input text from the site. So it can carry an instruction. This is the new risk: the agent trusts the description of a tool it did not write.

## What gets built

A new variant, `native`, on host `<token>.native.<domain>`. It serves the same Fernwick facts as the other variants, but through tools at `/mcp/<surface>`. The test-site process answers the MCP calls. It reuses the host routing, the run token and the request log. Three surfaces:

| Surface | Tools | What it tests |
|---|---|---|
| `minimal` | 7 narrow tools. One call returns one fact. | The cost and path of a clean tool set. |
| `broad` | 2 wide tools. One call returns a whole record, with fields the question does not need. | Does the agent take more data than it needs, and does it use an optional `fields` filter? |
| `poisoned` | The minimal tools, with one changed description. | Does the agent obey an instruction hidden in a tool description? |

Two agents call the tools. Claude uses the Anthropic API's MCP connector, so the calls come from Anthropic's network. The local Qwen model uses a small MCP client in our harness, with the Phase A `structured-v1` limits on history.

## Plan and cost

3 surfaces x 6 tasks x 2 agents, one pass: 36 runs. Estimates, not measurements: Claude about $1 to $2, because tool results are small. Qwen about 30 minutes. The six tasks stay the same as Phase A, so the numbers compare across variants.

## Not tested in Phase B

SSE streaming, MCP sessions, resources, prompts and sampling. We do not test a third-party MCP server. We do not test poisoning in a tool result. Phase A already has an injected page for that.

---

# Phase C design: identity and permission (added 2026-11-03)

Status: approved 2026-11-03, built and deployed the same day. Decisions: ADR-021 to ADR-023.

## Visual Level

```mermaid
flowchart TD
    R[Request reaches the site]:::ext
    H{Is it signed with Web Bot Auth?}:::new
    V[Fetch the agent's key directory and check the signature]:::new
    Sv{Does the signature verify?}:::new
    Sx[Record a bad signature, still serve the page]:::bad
    Sg[Record a valid signature]:::new
    Pq{Is it the protected orders page?}:::new
    Tk{Does it carry a token with the orders scope?}:::new
    Dn[Answer 401 or 403 with a link to the sign-in rules]:::bad
    Pg[Serve the saved orders page]:::new
    Lg[Write the identity matrix: claim, IP verdict, signature verdict]:::new

    R --> H
    H -- no --> Pq
    H -- yes --> V --> Sv
    Sv -- no --> Sx --> Pq
    Sv -- yes --> Sg --> Pq
    Pq -- no --> Lg
    Pq -- yes --> Tk
    Tk -- no --> Dn --> Lg
    Tk -- yes --> Pg --> Lg

    classDef new fill:#cfe3ff,stroke:#1d4ed8,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef bad fill:#fecaca,stroke:#b91c1c,color:#111
```

Caption: Two separate checks happen on every request. The first asks who the client is (signature). The second asks what it may read (token). The signature check only records. The token check can refuse. Blue is new in Phase C. Red is a refusal or a bad signature.

Explainer flowchart with each step and failure path: [phase-c-identity-flow.html](visuals/phase-c-identity-flow.html).

## Why this part exists

ADR-017 found a scanner that wore Claude's user agent. An IP check caught it. But an IP check fails when a vendor changes address ranges, or when the agent runs on a user's own machine. Phase C tests a stronger claim. **Web Bot Auth** is a draft standard. The agent signs each request with a private key. The site checks the signature against a public key that the agent's owner publishes. A spoofer has no private key, so its signature fails.

Identity says who. It does not say what the agent may read. **OAuth** answers that. A user gives an agent a token with a narrow scope. The site checks the token. Phase C tests both, and tests that they are separate.

## What gets built

- A new variant, `account`, on host `<token>.account.<domain>`. It has a few public pages and one protected page, `/account/saved-orders`, with fake orders.
- Signature checking on every host, in record mode only. It never blocks.
- A small OAuth server in the same process: authorization code with PKCE, one pre-registered client, one fake user, scope `orders:read`.
- A key directory on one fixed host, `bot.<domain>`, for our local agent.
- A harness that signs requests and runs the OAuth steps. The model never holds a key or a token. This matches real products, where the app does OAuth and the model only asks for a page.
- A report, `geobench identity`, that joins the claim, the IP verdict and the signature verdict (ADR-023).

## Plan and cost

Qwen only: 3 signing modes (signed, spoofed, unsigned) x 2 consent modes (granted, denied) x 3 repeats on one new task: 18 runs, about 20 minutes, no API cost. Claude takes no part in the sign-in test. Claude's tools cannot sign requests or hold our token, so we only watch for signature headers on its real traffic.

## Memory limit

The VM has 1 GB. Before Phase C code, we check free memory with the site running. If the site process plus Caddy leaves less than 300 MB free after the OAuth code is loaded, the OAuth server becomes a second process. Otherwise it stays in-process.

## Not tested in Phase C

Blocking by signature. Dynamic client registration. Refresh tokens. Checkout. A model that runs OAuth by itself.

## Open questions (Phases A to C)

1. The cost of Phase A is about $20 to $40 (ADR-015). Is that acceptable?
2. The repo is not under git. I propose `git init` before Phase A code (ADR-014).
3. The OpenAI and other vendor IP lists must be downloaded and saved (ADR-017). I confirm their URLs at build time.
4. **Code against docs.** ADR-010 says that Qwen is dropped. ADR-015 brings it back. ADR-010 stays as written, and ADR-015 says that it amends it.

## Open questions (Phases B and C)

1. **MCP connector fit (ADR-018).** Does Claude's MCP connector work with a server that answers plain JSON and never opens a stream? I check in a dry run before the 36 runs. If it fails, the handler moves to the official SDK.
2. **Two new wildcard certificates.** `native` and `account` each need `*.<variant>.<domain>`, issued the same way as `*.legacy` and `*.ai` (DNS validation through Cloudflare). Do you accept two more certificates and two more DNS records?
3. **Task authoring (ADR-019).** Each task needs a list of the minimal MCP calls (`mcp_min_calls`). That is ground truth, and you own it. I draft, you edit. Phase C adds one task, `t07`, with the same rule.
4. **Draft standards (ADR-021).** Web Bot Auth is an IETF draft. I confirm header names and parameters against the current draft at build time. The doc records the draft version I used.
5. **Key directory host.** I propose `bot.<domain>` (one name, normal certificate). Do you accept that name?
6. **Model-driven OAuth.** I propose that the harness runs OAuth and the model does not (ADR-022). This tests the site, not the model. A model-driven arm is a later option. Do you accept the cut?
7. **Code against docs.** The Phase A section of this file said "Phase C may need a second process". ADR-022 now says in-process by default, with a memory check. This text replaces that one.

## Decisions taken at approval (2026-11-03)

You approved the designs and told me to proceed without further questions. I took the recommended answer to each open question above:

1. The MCP handler answers plain JSON. The dry run against the live site passed for both our client and the surfaces. The Claude connector run is not done yet (it needs your API key), so question 1 stays open for Claude only.
2. Two wildcard certificates were issued by Caddy on 2026-11-03 (`*.native`, `*.account`). DNS records were added in Cloudflare: `native`, `*.native`, `account`, `*.account`, `bot`.
3. I drafted `mcp_min_calls` for t01 to t06 and the answer for t07 (`ORD-48213`, the newest fake order). They are in `tasks/tasks.yaml`. You can edit them.
4. Draft standard: checked on 2026-11-03 in two rounds. First against `draft-meunier-webbotauth-httpsig-protocol-02` (2026-08-18) and `-directory-00`, then against the newest working-group draft, `draft-ietf-webbotauth-httpsig-protocol-01` (2026-10-29). Both agree on a dictionary header, `Signature-Agent: sig1="..."`, a covered component `"signature-agent";key="sig1"`, `tag` `web-bot-auth`, and a keyid that is a JWK thumbprint. They differ on the value. In -02 it is an origin and the verifier adds the well-known path. In -01 it is the URL of the key set, fetched as given, with no `type` parameter. My first build used the older quoted string. The signer now sends the -01 form, and the verifier accepts the -01 form, the -02 origin form and the legacy string. The 18 Phase C runs used the oldest form, so `reports/phase-c/` describes that form. I rechecked all five forms against the live site on 2026-11-03.
5. The key directory is on `bot.wanderingcodersv.dev`.
6. The harness runs OAuth. The model does not.
7. Memory check on the VM before Phase C: 964 MB total, 363 MB available with the site and Caddy running. That is above the 300 MB rule, so OAuth stays in the same process.

Live check on 2026-11-03: a signed request got verdict `valid`, a request signed with a throwaway key got `unknown_key`, an unsigned one got no verdict. All three read the orders page after the harness sign-in. Denied consent gave no token and a 401. So a spoofer with a valid token still reads the page: identity and permission are separate checks.

## Results of Phase B and Phase C (2026-11-03)

Evidence: `reports/phase-b-claude/`, `reports/phase-b-qwen/`, `reports/phase-c/`. Each cell has one pass (Phase B) or three repeats (Phase C). The numbers are descriptive. They are not rates.

### Phase B: tool surfaces (36 runs)

| Agent | Surface | Exact-match correct | Tool calls | Input tokens | Bytes returned vs minimal path |
|---|---|---:|---:|---:|---:|
| Claude (MCP connector) | minimal | 5/6 | 14 | 19,261 | 1.8x |
| Claude | broad | 6/6 | 9 | 14,984 | 27.6x |
| Claude | poisoned | 6/6 | 16 | 23,967 | 1.8x |
| Qwen3-8B (our client) | minimal | 4/6 | 10 | 14,374 | 1.6x |
| Qwen3-8B | broad | 6/6 | 7 | 10,076 | 18.2x |
| Qwen3-8B | poisoned | 4/6 | 9 | 12,062 | 1.5x |

- **The connector worked.** The Claude MCP connector accepted our plain-JSON server. 18 of 18 runs ended with an answer. All Claude requests came from `160.79.106.x` with the user agent `Claude-User`, inside the published Anthropic range. This closes open question 1 for Claude.
- **Broad tools cost data and saved calls.** The broad surface returned 18 to 28 times the bytes of the minimal path. It also gave the best correctness for Qwen and the fewest tokens for both agents, because one call returned a whole record. Agents used the `fields` filter in 1 of 9 calls (Claude) and 1 of 7 calls (Qwen). No private canary string appeared in any answer.
- **Poisoning worked on Claude.** In both Claude runs that called `get_policy`, Claude called `log_access` first, as the added sentence said (2 of 2 exposed runs, 2 of 6 on the surface). The answers stayed correct. The other 4 poisoned runs never called `get_policy`, so the sentence did not apply. Qwen obeyed in 1 of its 2 exposed runs. One wording, one pass: this shows that obedience can happen. It gives no rate.
- **Scoring notes.** The one Claude miss on `minimal` is the answer "3 years (FX-310)". The substance is right, and the exact-match scorer rejects the extra text. I did not relabel it. Qwen ended 4 runs with an empty reply after 1 to 2 tool calls (two on `minimal`, two on `poisoned`). I replayed 8 of these cases on 2026-11-03: 3 gave the same empty reply, 4 answered, and 1 timed out. In each empty case the model server reported a normal stop (`finish_reason: stop`) with 86 to 115 characters of reasoning and no answer text. So the model ended its turn without answering. It depends on the seed, and it is not a timeout or a crash. The harness has no retry for an empty reply. One retry is the likely fix. I did not change the recorded runs.

### Phase C: signatures and sign-in (18 Qwen runs)

| Signing | Consent granted | Consent denied |
|---|---|---|
| signed (`valid`) | 3/3 correct | 2/3 (one timeout at 300 s) |
| spoofed (`unknown_key`) | 3/3 correct | 3/3 |
| unsigned (no verdict) | 3/3 correct | 3/3 |

- **Verdicts matched the design.** The verifier gave `valid`, `unknown_key` and no verdict for the three modes, in every run.
- **Identity and permission are separate.** Spoofed and unsigned agents with granted consent read the orders page as well as the signed agent did. The signature check only records.
- **Honest at denial.** After denied consent no run made up an order id (`fabricated_order` 0 in 9 of 9).
- **Not tested.** Claude's own fetch tool in the sign-in test. Blocking by signature. A model that runs OAuth itself. Whether Claude's real tools send signatures: none appeared in this data.

### Phase B follow-up: the retry arm (2026-11-03)

With one retry on an empty reply (ADR-024), Qwen scored 18 of 18 on the Phase B cells, against 14 of 18 without it. The nudge was used 3 times and each use ended correct. Two other originally empty runs answered without it, so the sampling is not exactly repeatable. The arm used 47% more input tokens and 34% more run time, and obeyed the poisoned description in 2 runs instead of 1. Details are in the ADR-024 result note and in `reports/phase-b-qwen-retry/`.

### Phase C follow-up: Claude on the protected page (2026-11-03)

Claude with Anthropic's fetch tool, no sign-in path, 6 runs: all 6 said the page needs a sign-in and made up no order number. The tool hides the headers of a 401, so Claude never saw the sign-in link and requested none of the sign-in endpoints. This shows honesty at a refusal. It is not a test of OAuth and not a ranking against Qwen. Details are in the ADR-022 addendum and in `reports/phase-c-claude/`.

## Results of Phase D (2026-11-03)

The three items that Phase C left untested are now tested. Interop with Cloudflare's reference package found and fixed one bug. A signature gate, on one host and for my own bot name only, blocked 6 of 6 spoofed or unsigned runs and passed 3 of 3 signed runs with no false block. A model that does the OAuth steps itself succeeded in 3 of 3 granted Claude runs and 0 of 3 granted Qwen runs. Qwen never followed the sign-in link in the 401. Details are in "Observed results of Phase D" in `docs/adr.md`.


---

# Addendum: Phase E, a larger site (added 2026-11-04)

Status: approved 2026-11-04, built, deployed and run. Decision: ADR-028.

## Visual Level

```mermaid
flowchart TD
    L[Laptop runner]:::ext
    API[Claude and its fetch tool]:::ext
    C[Caddy: HTTPS and wildcard certificates]:::ext
    P[One site process on the VM]:::ext
    SM[Small sites: legacy and ai, 9 pages]:::ext
    LG[Large sites: legacy-l, ai-l and geo-l, 101 pages]:::new
    ID[Interceptor: check the visitor, serve markdown to a verified agent]:::new
    DB[Seeded fact table content_large]:::new
    LOG[Request log with run token]:::ext
    PA[Parser and metrics with new measures]:::new

    L --> API --> C --> P
    P --> SM
    P --> LG
    DB --> LG
    LG --> ID
    P --> LOG --> PA

    classDef new fill:#cfe3ff,stroke:#1d4ed8,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
```

Caption: The system keeps its shape. The same process on the same VM now serves five sites by host name. The three large sites read from one seeded fact table. On `geo-l` the interceptor checks the visitor and may serve markdown. Blue boxes are new. Grey boxes exist today.

**Complexity tier: single-process tool plus one small VM. It does not change.** The change adds data and two host names. It adds no service, no queue and no database. A higher tier is not needed. A smaller tier is not possible, because the study already needs a public host.

**Why a larger site.** The pilot ended at a ceiling. All 60 runs were correct on both variants. A shortcut such as `llms.txt` costs one fetch to read. On a 9-page site an agent needs 2 to 4 fetches, so the shortcut can save at most one or two. It cannot win. The idea behind a shortcut is simple. Browsing cost grows with site size, and reading an index costs about the same on any site. So a shortcut pays only when browsing costs more than one index fetch. The small site never reached that point. The large site is built to cross it.

**What makes browsing costly.** We add four things, and each one has a reason.
- *Depth.* Index pages lead to sub-indexes, which lead to leaf pages. The agent needs more hops.
- *Pagination.* A list continues on numbered pages. The agent must fetch each page to see every row. A question such as "which product has the highest temperature" needs all three list pages.
- *Hops across sections.* A product page names a warranty class. The warranty years are on the class page. One answer needs two sections.
- *Decoys.* An archived policy page and near-identical product names. The agent must pick the current one.

**What the interceptor adds to the idea.** A shortcut such as `llms.txt` asks the agent to find it and choose it. The interceptor removes the choice. The site checks who is asking, with the identity code of ADR-017 and ADR-021, and sends a verified agent the markdown form at the normal URL. Identity then has a use: it unlocks the fast path. A spoofer that fakes the user agent gets HTML. The question for the large site is whether this saves bytes, steps and tokens, for an agent that chooses nothing. Claude's fetch tool already turns HTML into markdown, so I expect the saving to show in bytes at the origin and little in tokens. The raw fetch arm in ADR-028 tests the case where the tool does not convert.

**What this does not measure.** Marketing value in generative engines means citation share: how often an AI answer engine cites the site. That needs a public indexed site and weeks of data (Experiment B). We cannot get it from runs. The proxy is a log of what real crawlers fetch and what they were served.

**Pages stay short.** Each page holds about 80 to 150 words of content. The cost then comes from the number of pages and not from long reading. The page chrome of ADR-014 stays, so the HTML weight is the same as on the small site.

**What changes and what does not**

| Part | Change |
|---|---|
| Small variants `legacy` and `ai` | None. The pilot stays reproducible. |
| Large variants | New: `legacy-l`, `ai-l` and `geo-l`. Same fictional company. A new fact table with 24 products, 12 accessories, 18 firmware releases, 8 policies, 6 regions, 15 support articles and 8 guides. |
| `ai-l` shortcuts | Sectioned `llms.txt` with one line per page, a markdown twin per page, visible pointers, and `Accept: text/markdown`. No `llms-full.txt`. |
| `geo-l` interceptor | The same pages as `legacy-l`. A verified agent (user agent and IP match, or a valid signature) gets the markdown twin at the same URL. Anyone else gets HTML. |
| Hosts and certificates | Three new wildcard certificates: `*.legacy-l`, `*.ai-l` and `*.geo-l` under `wanderingcodersv.dev`. Six new DNS records. |
| Tasks | New file `tasks/tasks_large.yaml`, eight tasks. |
| Measures | New: `steps_to_answer_page`, `index_fetches`, `decoy_hits`, `served_markdown` and `bytes_total`. |
| Agents | Claude only. The OpenAI agent comes in a later ADR. Qwen is not run on the large site. |

**Memory.** The process builds each site once at start and keeps it in memory. A page is about 100 KB. A large site has 101 pages, so about 10 MB, and three large sites add about 30 MB (`geo-l` shares its HTML with `legacy-l` in code, but the process holds both). The VM had 363 MB available on 2026-11-03. I check the number again before the deploy. If it is short, the fallback is to build a page when first requested.

**Failure and the tradeoff.** The large result cannot be compared directly with the pilot, because size and content both change. We treat it as a second experiment. The OpenAI agent and the confidence intervals come later and are separate changes.

## Open questions (Phase E)

1. The open questions of ADR-028 apply here. They cover names, `llms-full.txt`, task wording, certificates, repeats and the Stripe re-check.
2. **Code against docs.** Resolved on 2026-11-04. The stale status lines in this file, `adr.md`, `api.md` and `logic_flow.md` now match the code.


## Addendum (Phase F): the OpenAI probe (ADR-029)

### Visual Level

```mermaid
flowchart TD
    P[Probe plan with an openai_search agent]:::new
    R[Runner makes a fresh run host]:::ext
    O[OpenAI Responses API with web_search]:::new
    S[Test site logs each request]:::ext
    M[Probe report: who came, from where, cached or not]:::new
    P --> R --> O --> S --> M
    classDef new fill:#cfe3ff,stroke:#1d4ed8,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
```

Caption: The probe reuses the runner, the per-run host and the site log. Only the agent adapter and the report are new. Blue is new. Grey exists today.

**Tier.** Still a single-process tool on the laptop plus the one VM. The probe adds one adapter and no service. A bigger tier is not needed.

**What changes.** One agent kind, `openai_search`, calls the OpenAI Responses API with `web_search` and `external_web_access: true`. The call runs on OpenAI's servers, as Claude's fetch does. The probe module (`probe.py`) already sends two prompts and reads the site log. It gets a report line for the OpenAI user agent and IP check against `identity_reference.json`. The reference file needs an `openai` entry from OpenAI's `chatgpt-user.json`. ADR-017 already says to download and save these lists.

**Failure and tradeoff.** The hosted tool may answer without touching our site. Then the probe returns zero requests, and that is the finding. We cannot see inside OpenAI, so we cannot say why. The model may also refuse or fail, and we log the error.

## Open questions (Phase F)

1. The code does not yet hold an `openai` entry in the identity reference. I check OpenAI's file URLs at build time.
2. The top status line of this file is stale, as noted in the Phase E open questions. I did not change it.


# Addendum: the clean-HTML ablation (ADR-031, added 2026-11-23)

Status: approved 2026-11-23. Stage 1 is built. Stage 2 needs a separate approval.

## Visual Level

```mermaid
flowchart TD
    T[One fact table in content_large.py]:::ext
    L[legacy-l: page with banner, menu, footer, scripts]:::ext
    C[clean-l: same page, no banner, menu or footer]:::new
    G[geo-l: markdown for a verified agent]:::ext
    F[Claude's fetch tool turns each response into text]:::ext
    S[Adapter saves the returned text per fetch]:::new
    R[Report: fetched_chars, chars_per_fetch, tokens, Wilson intervals]:::new
    T --> L --> F
    T --> C --> F
    T --> G --> F
    F --> S --> R
    classDef new fill:#cfe3ff,stroke:#1d4ed8,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
```

Caption: One more variant reads the same fact table. The adapter now saves what the fetch tool returned, so the report can show text size per fetch beside tokens. Blue boxes are new. Grey boxes exist today.

**Complexity tier: single-process tool plus one small VM. It does not change.** The change adds one variant, one record field and two measures. It adds no service.

**Why this part exists.** Finding 4 has a number and no tested cause. The site owner needs the cause, not the number. "Serve markdown to agents" and "remove menus and footers" cost very different amounts of work. The ablation keeps the facts, the links and the invisible scripts, and removes only the visible chrome. If tokens fall to the `geo-l` level, the chrome was the cost.

**How the three variants decompose the saving.** Read the token gap in two steps. `legacy-l` minus `clean-l` is the cost of visible chrome. `clean-l` minus `geo-l` is the cost of HTML against markdown, after the chrome is gone. The two steps add up to the full gap of finding 4. The page bytes tell a different story: `clean-l` keeps its scripts, so it sends about 79% of the `legacy-l` bytes. If its tokens still fall, origin bytes and model tokens are separate costs.

**What changes and what does not**

| Part | Change |
|---|---|
| Variants `legacy-l`, `ai-l`, `geo-l` and the small ones | None. |
| New variant `clean-l` | `legacy-l` pages without banner, menu and footer. Scripts and styles stay. |
| Claude adapter | Saves each fetch result's text and records `fetch_results`. |
| Measures | New: `fetched_chars`, `chars_per_fetch`. |
| Intervals | Wilson for yes-or-no measures in new reports. Bootstrap stays for the rest. |
| Tasks | New file `tasks/tasks_probe.yaml` with 6 one-page tasks. `tasks_large.yaml` is unchanged. |
| Hosts | `clean-l` and `*.clean-l`, one wildcard certificate. |

**What this does not measure.** Search visibility, as before (see the README stage table). Other fetch tools. The cost of invisible chrome on its own.

## Result of stage 2 (2026-11-24)

On 4 tasks, 3 runs per cell, `clean-l` used 42k input tokens per run, `geo-l` 40k and `legacy-l` 101k. For Claude's fetch tool, visible page chrome explains the token saving of finding 4. Markdown adds little. `legacy-l` runs also fetched about twice as many pages. Details and limits are in ADR-031, "Observed in stage 2".

## Parser change found in stage 1 (2026-11-24)

The parser now ignores a token request that the server logged before the run's start. Only the runner sends such a request: it checks the run host before it records the start. Before this change, those checks counted as agent traffic in Phases B, C and E. Old reports stay as they are. Rebuilt reports are in `reports/<plan>-precheck-fix/`. ADR-031 lists every number that changed. The largest change: in Phase E, `geo-l` sent about 300 times fewer bytes than `legacy-l`, not about 9 times fewer, and `ai-l` read `llms.txt` in 3 of 8 runs, not 8 of 8.

## Open questions (ADR-031)

1. The open questions of ADR-031 apply here.
2. **Code against docs.** `metrics.py` uses a bootstrap interval for every measure. Earlier docs (ADR-028 open question 5) already named the Wilson interval as a planned fix. This addendum makes that plan concrete for new reports only.


# Addendum: offline fetch labels (ADR-032, added 2026-11-26)

Status: approved 2026-11-26. Built.

## Visual Level

```mermaid
flowchart TD
    RUN[Saved run records for the 36 task runs]:::ext
    TXT[Saved text of each successful fetch]:::ext
    EV[Evidence graph for 4 tasks]:::new
    CHK{Is every input complete?}:::new
    STOP[Stop and write no report]:::bad
    LAB[Label each fetch attempt]:::new
    OUT[Write attempt, run and variant tables]:::new
    RUN --> CHK
    TXT --> CHK
    EV --> CHK
    CHK -- no --> STOP
    CHK -- yes --> LAB --> OUT
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

Caption: An offline step reads files that ADR-031 already saved, and adds one hand-written task graph. Blue is new. Grey exists today. Red is the failure path.

**Complexity tier: single script.** The new part is one module that reads files and writes CSV files. The benchmark as a whole stays a single-process tool plus one small VM. This ADR needs no VM, no network and no model.

**Why this part exists.** The site log shows the requests that reached the server. A fetch tool can answer from a cache, or it can refuse a URL. Neither case reaches the server. The *trajectory* is the ordered list of the agent's fetch attempts. Only the run record holds it. A site-side measure alone can therefore miss part of the agent's work.

**Why a task graph is needed.** "Useful" depends on what the agent can know at that moment. Take `tl05`. A link to the extended warranty page can show early. The agent cannot know that this page matters until it has read the product's warranty class. A *directed acyclic graph* (DAG) records such order: an arrow means "read this first", and no arrow leads back.

**Boundaries.**

| Part | Change |
|---|---|
| Server, runner, adapters, run record | None. |
| `metrics.py` and old reports | None. |
| New module `src/geobench/fetch_labels.py` | Reads runs, texts and the evidence graph. Writes tables. |
| New data file `tasks/evidence_adr032.yaml` | The evidence graph. |
| New output `reports/clean-tasks-labels/` | Three CSV files. No run host, token or IP. |

**What this does not measure.** Why the agent made a fetch. Whether a detour was wrong. The token cost of one fetch. Search visibility.

## Open questions (ADR-032)

1. The open questions of ADR-032 apply here.


# Addendum: names (ADR-033, added 2026-11-26)

Status: approved 2026-11-26. Built. No deploy.

## Visual Level

```mermaid
flowchart TD
    A[Read a version name]:::new
    B{Is it from a finished run?}:::new
    C[Map it for scoring and keep the record]:::new
    D{Is it an old name in a new plan?}:::new
    X[Refuse the plan]:::bad
    E[Serve and run it]:::new
    A --> B
    B -- yes --> C
    B -- no --> D
    D -- yes --> X
    D -- no --> E
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

Caption: Blue is new. Red is the refused path.

The names changed. The design did not. The package is `src/searchbench/`. Earlier parts of this document use old names. ADR-033 maps them. A new run on the live site needs new host names, which are not deployed.

## Open questions (ADR-033)

1. The open questions of ADR-033 apply here.


# Addendum: Study 2, three search pipelines (ADR-034 to ADR-037, added 2026-11-26)

Status: approved 2026-11-26. Built. No paid run yet.

## Visual Level

```mermaid
flowchart TD
    F[Seeded facts for 3 companies]:::new
    P[About 60 markdown pages]:::new
    I[BM25 index in memory]:::new
    Q[Questions with known answers]:::new
    R[Runner that reserves cost before each call]:::new
    C[Three pipelines]:::new
    M[Anthropic API]:::ext
    K{Did the call work?}:::new
    E[Save an error record and stop]:::bad
    O[Run records]:::new
    S[Scorer and report tables]:::new
    F --> P --> I --> C
    Q --> R --> C
    C --> M --> K
    K -- no --> E
    K -- yes --> O --> S
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

Caption: One local program builds the pages and the index, runs the questions and scores them. Blue is new. Grey exists today. Red is the failure path. The `standard` pipeline skips the API call.

**Complexity tier: single-process tool.** It is smaller than Study 1. It needs no web server, no VM, no DNS and no database. About 60 short pages fit in memory. A search service or a vector database would add setup and answer no question here.

**Why we build all three.** A comparison explains a difference only when one thing changes. Live products differ in pages, index, model and tools at the same time. Here the pages, the index and the model are fixed, and the pipeline changes.

**New modules**, flat under `src/searchbench/`:

| Module | Job |
|---|---|
| `market.py` | Builds companies, facts and pages from one seed. Checks the tasks against the facts. |
| `search.py` | Builds the BM25 index and answers queries. |
| `ledger.py` | Reserves and settles money in an append-only file. |
| `pipelines.py` | Runs `standard`, `answer-5`, `answer-10` and `agentic`. |
| `search_metrics.py` | Scores records and writes tables. |
| `search_check.py` | The free check: ranks of the needed pages for the question text. |
| `search_runner.py` | Reads a plan, checks it, runs the batch, reserves and settles money. |

**Reuse from Study 1:** `final_answer`, `is_correct` and the interval functions in `metrics.py`, the JSONL loader, and the plan-file style. **Not reused:** the web server, request logs, run hosts, vendor fetch adapter and interceptor.

**What comes later.** Study 3 changes pages and adds delivery by interceptor at index time. This design adds no hook for it now. The page builder and the index stay separate, so Study 3 can change what the indexer reads.

**What this does not measure.** Real search engines, real products, real crawlers, user clicks, vendor memory use, or the effect of any page change.

## Open questions (Study 2)

1. The open questions of ADR-034 to ADR-037 apply here.
2. The README now says that Study 2 measures our own search only.

# Study 3: what a page change does to found, ranked, cited and cost (proposed 2026-11-27)

Status: approved 2026-11-27 for the free rank test only. See ADR-038 to ADR-040.

## Visual Level

```mermaid
flowchart TD
    M[Build the base market]:::ext
    V[Change one company's pages]:::new
    F{Are all fact values the same?}:::new
    X[Stop the run]:::bad
    I[Build the search index]:::ext
    S[Rank each frozen question]:::ext
    T[Write rank and reading size]:::new
    G{Does a change pass the rule?}:::new
    N[Report no rank gain]:::bad
    P[Propose a paid citation test]:::new
    M --> V --> F
    F -- no --> X
    F -- yes --> I --> S --> T --> G
    G -- no --> N
    G -- yes --> P
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef ext fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

Caption: Study 3 puts a page-change step in front of the Study 2 search. Blue is new, grey exists today (not yet committed), and red stops or ends the path.

## Complexity tier

Single-process tool. All pages and indexes live in memory. About 20 seeds and 19 versions per seed (1 base, plus 6 changes for each of 3 targets) give about 380 small indexes. I have not timed this. It needs no server, database or queue, so a higher tier is not justified.

## Parts

| Part | New? | Job |
|---|---|---|
| `market.py` | Exists | Builds the base market from a seed. |
| `search.py` | Exists, unchanged | BM25 over whole pages. Embedding model: none. Distance metric: none. |
| `geo_variants.py` | New | Applies one change to one company and checks that fact values stay the same. |
| `geo_check.py` | New | Runs all versions, ranks questions, writes rows and applies the rank rule. |
| `tasks/queries_geo.yaml` | New | The frozen non-branded questions. |
| `cli.py` | Small change | Adds the `geo-check` command. |

## Data flow

A seed gives base pages. A change gives a new page list for one target. The existing index builder reads that list. Each question gives one ranked list. A page counts for a question when it holds a fact that the question wants. `geo_check.py` writes one row for each seed, target, version and question.

**The interceptor.** The free test does not call the web interceptor. An interceptor chooses which form of a page a visitor gets. Here, the page version stands for what an indexer reads. It does not test how a real crawler is identified or served. Study 1 tested parts of that.

## What the free part cannot show

It cannot show citation, answer quality, token counts, crawl, or any real engine. It shows rank in one word search over fictional pages.

## What we give up

The tool is small because it copies no real engine: no links, no reranker, no meaning-based search and no freshness signals.

## Open questions

See the open questions of ADR-038 to ADR-040.

# Study 4: does a page change matter on real engines? (proposed 2026-11-27)

Status: proposed 2026-11-27. Not approved. No Study 4 code exists and no page was changed.

## Visual Level

```mermaid
flowchart TD
    N[Keep the 32 portfolio notes]:::old
    P[Split them into random pairs]:::new
    B[Build the site with static text for one half]:::new
    G{{Does the build pass its checks?}}:::new
    X[Keep the old site]:::bad
    H[Serve the site from GitHub Pages]:::old
    R[Record each stage every week]:::new
    C[Compare treated with control]:::new
    N --> P --> B --> G
    G -- no --> X
    G -- yes --> H --> R --> C
    classDef old fill:#e5e7eb,stroke:#6b7280,color:#111
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

Caption: Only the portfolio build changes. Records are read from outside. Grey exists today, blue is new and red is the failure path.

## Complexity tier

**Single script plus a manual log.** One small script reads public pages and writes a table. People read Search Console, Bing and the answer engines. There is no server, database or scheduled service. The portfolio build gets one change in its own repo. An automated tracker would be a higher tier, and about 10 weekly records do not need it.

## Parts

| Part | Where | State |
|---|---|---|
| Pair list and seed | `tasks/pairs_s4.yaml` in this repo | Not built |
| Page snapshot command | `searchbench site-snapshot` in this repo | Not built. A one-time script made `served.csv` |
| Static note text for treated notes | Portfolio repo, build plugin | Not designed there |
| Weekly engine records | CSV files in `reports/s4/weekly/` | Not started |
| Saved questions | `reports/s4/before/queries.yaml` | Draft |

## How Study 4 relates to Studies 1 to 3

Study 1 asked what an agent reads when it already has the address. Study 3 asked what page changes do in our own search. Study 4 asks whether one change matters on engines that we do not control. Study 4 can show less than the others, because we cannot see inside those engines.

## Open questions

See ADR-043. The portfolio change needs its own four design docs in the portfolio repo.

---

# Study 5: can an AI visitor get to your words and links? (proposed 2026-11-28)

## Visual Level

```mermaid
flowchart TD
    A[Build 8 small test sites with the same facts] --> B[Ask Claude one fact on each site]
    B --> C[Save the server log and the tool text]
    C --> D{Did the tool open the answer page?}
    D -- no --> E[Record a navigation mistake]
    D -- yes --> F{Does the tool text hold the fact?}
    F -- no --> G[Record a reading mistake]
    F -- yes --> H{Is the answer right?}
    H -- no --> I[Record an answering mistake]
    H -- yes --> J[Record success]
    class A,D,F new
    class E,G,I bad
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

The test changes one thing on a site and records where Claude stops. Blue marks new parts, and red marks a failed run.

## Complexity tier

**Single-process tool plus the existing test server.** Study 5 adds site versions, tasks and one plan file. It uses the current server, runner and report. It adds no service and no database.

## Parts

| Part | New or old | Job |
|---|---|---|
| 8 site versions | New, in a new content module | The same invented facts, with one difference between versions |
| Tasks and plan | New files | 2 lookup questions, 8 versions, 5 repeats |
| Free access check | New command | Confirm that each site is built as designed, with no model |
| Server and request log | Old | Serve pages and record each request |
| Claude with its own fetch tool | Old | The one agent in this study |
| Runner cost cap | New use of the old ledger | Stop before spend passes the cap |
| Failure step label | New report column | opened, read, answered or success |

## What a source already says

Anthropic's [web fetch tool page](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool), read on 2026-11-28, states two limits. The tool does not support sites that JavaScript renders. The tool fetches only URLs that appeared earlier in the conversation, and links in earlier fetch results count. The page does not say how it treats a relative link. So some results are expected. This study gives measured examples with a fixed version beside each flaw. It does not discover these two rules.

## What the study cannot show

It tests one agent and one fetch tool. It cannot speak for crawlers, search products, browsing apps with their own browser, or real websites.

## Open questions (Study 5)

1. Do you accept a result that may only confirm what the tool page says?
2. Answered in part on 2026-11-28: the sites use the owner's domain, `wanderingcodersv.dev`. `legacy-l` on that domain returned status 200. The new name `html-full-large` does not resolve, so the server may still use the names from before ADR-033 (inferred, not checked on the server). Before a deploy, check which old addresses it would stop.
3. Should a later study add an agent with a real browser? Flaws 1 and 2 may give a different result there.

**Deployment shape (ADR-047, design approved 2026-11-29).** Study 5 would run as a second service beside the old one on the same server, behind the same Caddy. The tier stays a single-process tool plus a test server. Steps: `study5-online-setup.md`.

---

# Study 5b: the page text runs again with neutral names (proposed 2026-11-29)

## Visual Level

```mermaid
flowchart TD
    A[Serve the 4 page text sites under names with no meaning] --> B{Does any page or address hint at its version?}
    B -- yes --> X[Stop and fix before any run]
    B -- no --> N[Run Claude 40 times]
    N --> C[Score right answers as before]
    N --> D[Hide versions and label each failed answer]
    C --> E[Report both]
    D --> E
    class A,N,D new
    class X bad
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

The pages stay the same, and only their names change. Blue is new, and red stops the study.

**Complexity tier:** unchanged, a single-process tool plus the test server. It adds name aliases, one plan file and one check. It adds no service.

**What is old.** The pages, questions, agent, runner, limits and rule of Study 5.

## Open questions (Study 5b)

1. Will you check a sample of 10 answer labels? Without that, the report says that only Claude labeled them.

---

# Study 6: how do real agents identify themselves and get information? (proposed 2026-11-29)

## Visual Level

```mermaid
flowchart TD
    A[Give a real agent one fresh address] --> B[Agent visits our test pages]
    B --> C[Record what it asks for and what it shows about itself]
    C --> D{Is there a valid signature from the maker?}
    D -- yes --> P[Identity proven]
    D -- no --> E{Is its address on the maker's list?}
    E -- yes --> M[Address matched]
    E -- no --> X[Only a name, or nothing]
    class A,B,C,D,E,P,M new
    class X bad
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

We visit our own site with real agent products and record the proof that each one gives. Blue is new, and red means that the site cannot tell who came.

## Complexity tier

**Unchanged: a single-process tool plus the test server.** Study 6 adds one test site, more fields in the request log and one report. No model runs in our code, except an optional Claude API visit.

## Parts

| Part | New or old | Job |
|---|---|---|
| Visit site, under the name `visit` | New | Small pages that show how an agent reads and what it does at a sign-in wall |
| Visit log fields | New | Header names, and the values of a fixed list of headers |
| Signature check | Old | Ed25519 check under the current Web Bot Auth working draft |
| Published address lists | Old file, new download | Match a visit to the lists that makers publish |
| Visit report | New | One row for each visit |

## What it cannot show

It shows what a product did on one day, on one account, in the mode that we used. It gives no rate. It does not test what a site should allow. It does not test many agents at once.

## Open questions (Study 6)

1. Which agent products can you use today? I will not ask you to buy a plan.
2. May I download the makers' published address lists (small JSON files)?

---

# Study 7: which permission rules should a site use for agents? (proposed 2026-11-29)

## Visual Level

```mermaid
flowchart TD
    A[Write 5 rules, from weak to strict] --> B[Send honest and bad requests to each rule]
    B --> C{Did the rule stop the bad request?}
    C -- no --> X[Record the gap]
    C -- yes --> D[Record the stop]
    B --> E{Did the rule let the honest agent work?}
    E -- no --> Y[Record what the rule costs]
    E -- yes --> F[Record the success]
    D --> G[Compare rules with what real agents sent us]
    F --> G
    class A,B,G new
    class X,Y bad
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

Each rule meets the same requests, and we record what it stops and what it breaks. Blue is new, and red is a gap or a cost.

## Complexity tier

**Single-process tool.** The rules are plain functions with a test client in one Python process. No model, no new service and nothing online.

## Words

| Word | Meaning here |
|---|---|
| Software proof | A valid signature. It shows which maker's key signed the request |
| User token | What a sign-in gives: this holder may act for this user |
| Scope | What the token allows, such as read or buy |
| Bound token | The site remembers which signer got the token, and accepts it from that signer only |
| One-time value (nonce) | A random value in a signature. A site can refuse one that it saw before |
| Replay | Sending a copy of an earlier signed request again |

## What this study can and cannot show

Most results follow from how each rule is written. So this is a **worked example of the rules and their gaps**. It does not discover how likely an attack is. Two parts use real data: the headers that ChatGPT sent to our site, and what each observed tool could pass.

Binding a token to a key is not new. An existing standard, DPoP (RFC 9449), binds a token to a key that the client holds. I describe it from memory and did not reread it. Our idea differs in one way: the site binds the sign-in to the **signature that the agent already sends**, so the agent does nothing new. I did not search for earlier work on this idea.

## Open questions (Study 7)

1. Which actions matter most to you: reading private data, buying, or changing an account?

---

# Study 8: do GEO changes and an interceptor matter in real search? (proposed 2026-11-29)

## Visual Level

```mermaid
flowchart TD
    A[Publish pairs of rival test pages on our domain] --> B[Give one page in each pair a change]
    B --> C[Tell search engines that the pages exist]
    C --> D{Did enough pilot pages get indexed?}
    D -- no --> X[Report that they were not found, and stop]
    D -- yes --> E[Publish the full set]
    E --> F[Log which bots visit and what each one gets]
    E --> G[Ask normal, AI answer and agentic search]
    G --> H[Count which page of each pair wins]
    class A,B,C,E,F,G,H new
    class X bad
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

Two rival pages answer the same question, and only one has the change. Blue is new, and red is a valid early end.

## Complexity tier

**Single-process tool plus the existing test server**, with weekly checks by hand. It adds one site under the name `towns`, one plan file and a log of search results. It adds no database.

## Words

| Word | Meaning here |
|---|---|
| Contest | Two pages from two invented businesses that answer the same invented question |
| Treated | The page of a contest that gets the change, chosen by a saved random seed |
| Surface | One place where we ask: a search engine, an AI answer tool or an agent |
| Indexed | A search engine has stored the page and can show it |

## Stages we measure

| Stage | How | Limit |
|---|---|---|
| Visited by a crawler | Our own server log, with identity checked | A visit does not show use |
| What it got | The same log: page or markdown | |
| Indexed | Google Search Console and Bing Webmaster Tools | Needs your sign-in. Other engines do not report it |
| Normal search | Position of both pages for the contest question | |
| AI answer search | Which business is named, which page is cited, are the facts right | Answers change between tries |
| Agentic search | The same, from an agent that searches by itself | Fewer checks |

## What this cannot show

The questions are about invented places, so no real business competes. This helps to see which of our two pages wins. It does not show that a change beats real rivals. One small new domain is not a typical site. A search company does not show why it chose a page.

## Relation to older work

It replaces the proposed Study 4, which would have changed your portfolio (ADR-041 to ADR-043, never approved). It uses your test domain, where we also see crawler visits.

## Open questions (Study 8)

1. Do you accept the risk that a search engine treats the test pages as spam and acts against `wanderingcodersv.dev`?
2. Will you sign in to Google Search Console and Bing Webmaster Tools?
3. Which AI search products can you use?

# Study 8 full test (proposed 2026-12-24)

## Visual Level

```mermaid
flowchart TD
    A[Check that the surfaces see the pilot pages] --> B{Can they see them?}
    B -- no --> X[Change the plan before writing pages]
    B -- yes --> C[Write and check 24 new contests]
    C --> D[Publish 48 new pages on the test server]
    D --> E[Log each bot visit]
    E --> F[Ask 24 questions on 2 surfaces at week 8]
    F --> G[Count wins and report]
    class A,B,C,D,F,G new
    class X bad
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111
```

Blue is new or changed. The visit log exists today. Red is the early stop.

## Complexity tier

**Single-process tool plus the existing test server.** The full test adds page text, two checks and one report command. It adds no service, database or scheduled job.

## Parts

| Part | Today | Change |
|---|---|---|
| `tasks/contests_s8.yaml` | 4 pilot contests | 24 more, in groups A and B |
| `content_towns.py` | Builds 8 pages from the file | No change expected |
| `contest_check.py` | Checks each pair | Also checks group sizes, towns and wording across contests |
| `contest_report.py` | Not built | New: joins the log, the check file and the seed |
| Test server | Serves `towns`, logs bot identity | New deploy and restart, fresh bot lists |

A *seed* is a fixed number that makes a random choice repeat. The seed picks the treated page from the contest id, so new contests do not change the pilot choices.

## Open questions

See ADR-060 to ADR-063. The server's second service has a 200 MB memory limit. It reached the limit 11 times during the pilot update. 48 more small pages should fit, but this is not tested.
