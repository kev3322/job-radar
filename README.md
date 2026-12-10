# 🔎 job-radar

**English** · [Español](README.es.md)

**Job alerts for any country, role and language, scored against your profile.**

Every few hours job-radar searches **11 job sources at once**, drops the jobs that do not fit you
(work mode, location, salary, languages, seniority) and sends you the best ones, ranked by how well
they match, to **Telegram, email, Discord, Slack or n8n** (and from n8n to WhatsApp, Google Sheets,
Notion…). A **web dashboard** you can deploy to Vercel for free lets you track every application.

For each job it tells you **which of the requested skills you already have** and **which are
missing**: the keywords worth highlighting in your CV (if you really have them) or learning.

It runs for free on **GitHub Actions**: no server needed.

```
🔎 3 jobs for you · 12/09 07:00

1. Back-end Developer (Python/Django) · 68/100
🏷 HedgeApple · getonbrd
🌎 Remote · 📍 Remote
💰 3,000 - 5,000 USD/mo
🗣 Languages: EN B2
✅ You have: PostgreSQL, Git, Python, REST
📌 Missing / highlight: Django
Open job
```

## The easy way: on your computer, with a PDF

If you don't want to deal with GitHub, tokens or email, start here. Everything runs on your computer and,
on the schedule you pick, it drops a PDF with the new jobs into a folder of your choice.

**Windows**

1. At the top of this page: green **Code** button → **Download ZIP**. Unzip it anywhere.
2. Open the folder and double-click **`instalar.bat`**. If Python is missing it installs it (only once).
3. A window opens with a few questions. At the end you can run the first search right away.

**Mac or Linux**

```bash
git clone https://github.com/kev3322/job-radar.git
cd job-radar
bash instalar.sh            # or: bash instalar.sh --terminal  (to answer in the terminal instead)
```

The window (or the terminal, if you prefer it) asks for:

- your **CV** (PDF, Word, image or text). It reads it to guess your field and skills, and it stays on your computer.
- the **jobs** you are looking for, your level and the languages you speak.
- the **work modes** you accept (remote, hybrid, on-site), in order of preference.
- a **minimum salary** in USD per month. That is the only salary filter.
- your **priorities**: countries or regions in order (e.g. United States, Canada, LATAM), the language you'd rather
  work in, and whether jobs paid in dollars should go up. Priorities **sort**, they never hide anything: a job
  from a country you didn't list still shows up, just lower.
- the **folder** for the PDFs and **when** to search: every X hours or at fixed times (e.g. 08:00 and 18:00).
- whether you want a **notification** when a new PDF is ready (you can turn it off).

Each PDF has a summary and one card per job: **clickable** title and Apply link, match with your profile,
your CV %, priority, salary in USD, required languages, what you have and what you're missing.

If your computer was off at the scheduled time, it searches as soon as you turn it on. To change anything,
open `instalar.bat` (or `bash instalar.sh`) again. To stop the automatic search:
`.venv\Scripts\python -m job_radar unschedule` (Mac/Linux: `.venv/bin/python -m job_radar unschedule`).

Want to improve your CV first? The first screen has a **career-ops** button that explains what it is, shows its
GitHub stars and how to install it with three commands. It's optional.

## For any career, not only programmers

job-radar does not assume you write code. You tell it **your field** and **the jobs you want**, in your own words:

- `profile.yaml` → `fields: [health]` (or `sales_marketing`, `customer_service`, `finance_accounting`, `admin_hr`,
  `education`, `logistics_operations`, `hospitality_retail`, `engineering_construction`, `design_creative`, `legal`,
  `tech`; you can pick several) and `target_roles: ["nurse", "nursing technician"]`.
- **Every search uses your target roles** (or `search_terms` in config.yaml). Nothing is searched by default.
- Each field brings its own skill vocabulary in English, Spanish and Portuguese ("atención al paciente",
  "signos vitales", "conciliaciones bancarias", "CRM"…), so the match score and the CV % work for that field.
- Boards that list almost only tech jobs (Get on Board, Remote OK, We Work Remotely) are skipped for
  non-tech fields; set `enabled: true` on one to keep it. No degree? Fine: list the jobs and skills you have.

Not comfortable editing YAML? Run the **setup wizard**. It asks a few questions (in English, Spanish or
Portuguese), can read your CV to suggest your field and skills, and writes both files:

```bash
python -m job_radar init            # or: python -m job_radar init --lang es
```

## Features

| Step | What it does |
|---|---|
| **Collect (in parallel)** | 11 sources, all through public APIs or feeds (see below). |
| **Normalize** | One job model for every source; duplicates across boards are removed. Countries by ISO code or by name in English, Spanish or Portuguese. |
| **Analyze** | Work mode (remote / hybrid / on-site), **required languages with CEFR level** (English, Portuguese, French, German, Italian, Chinese, Japanese, Spanish; "nice to have" mentions are ignored) and monthly salary in USD using your exchange rates. |
| **Score (0–100)** | 70 % coverage of the skills the posting asks for (weighted by your level), 30 % match between the job title and the roles you want. Can read your skills straight from your CV (`cv_file`). |
| **Filter** | Work mode, where you can work on-site, which remote jobs accept you, minimum salary, your languages, age, title words, companies and minimum score. All optional. |
| **Notify** | Telegram (a card per job with an **Apply** button), email (a summary table plus a card per job with **Apply** and **Tailor CV** buttons), Discord, Slack or a JSON webhook (n8n, Make, Zapier). Salaries are shown converted to USD with **live exchange rates**. Jobs already sent are never repeated. |
| **Tailor your CV** | For every job: the keywords the employer asks for, ranked; an **ATS keyword match** against your CV; what to add (skills you have but your CV does not mention) and the gaps you must not claim; a tailored Markdown draft that only reorders and highlights your own lines; optional rewrite with Claude (XYZ / CAR bullets, never inventing experience). In the dashboard (private, in your browser) and on the command line. |
| **Track** | Web dashboard: jobs sorted by priority, status of each application (new → saved → applied → interview → offer), notes, export/import. |

### Sources

| Source | Coverage | Native filters |
|---|---|---|
| [freehire.me](https://freehire.me) | Millions of jobs from company career pages, worldwide | countries, regions, work mode, seniority, age |
| [Workable](https://jobs.workable.com) | Every company hiring through Workable | location |
| [Get on Board](https://www.getonbrd.com) | Tech jobs in Latin America | — |
| [Himalayas](https://himalayas.app) | Remote | candidate country |
| [Jobgether](https://jobgether.com) | Remote | location |
| [Jobicy](https://jobicy.com) | Remote | region (latam, europe, usa…) |
| [Remote OK](https://remoteok.com) | Remote | tag |
| [We Work Remotely](https://weworkremotely.com) | Remote | category |
| [Remotive](https://remotive.com) | Remote | — |
| Greenhouse / Ashby / Lever / Workable boards | Specific companies, plus a ready-made list of ~90 tech/AI companies from [career-ops](https://github.com/career-ops-hq/career-ops) (`lists: [career-ops]`) | title words |
| [JobSpy](https://github.com/speedyapply/JobSpy) (optional) | LinkedIn, Indeed, Glassdoor, Google Jobs | location, remote |

## Recommended flow: career-ops first, then job-radar

job-radar is built to work **with** [career-ops](https://github.com/career-ops-hq/career-ops) (MIT, by
[@santifer](https://github.com/santifer) and contributors), not to replace it. Each one does what it is best at:

| Step | Tool | What you do |
|---|---|---|
| 1. Improve your base CV, once | **career-ops** (on your computer, inside Claude Code or another AI CLI) | `npx @santifer/career-ops init`, give it your CV (PDF, Word…) and let it build and improve `cv.md`. |
| 2. Give that CV to job-radar | job-radar | Copy `cv.md` to your private job-radar copy and set `cv_file: cv.md` in `profile.yaml`. Update it whenever your CV changes (`.md`, `.pdf` or `.docx`). |
| 3. Get new jobs every few hours | job-radar (GitHub Actions) | Every job arrives with its match score, the **% of its keywords your CV mentions** and what to add. |
| 4. Tailor and apply to the ones you like | job-radar dashboard, or career-ops for a deep evaluation and the PDF | `job-radar tailor --top 5 --career-ops <career-ops folder>` queues them in career-ops. You read, you decide, you press Submit. |
| 5. Hired? | job-radar | Set `JOB_RADAR_ENABLED` to `false`, or `paused: true` / `pause_until: 2027-03-01` in `config.yaml`. |

**Two different percentages:** the **match score (0-100)** compares the posting with the skills and roles in
your `profile.yaml`. The **CV %** (ATS) is the share of the posting's keywords that your CV text actually
mentions. A high match with a low CV % means "you fit, but your CV does not say so yet": tailor it.

## Quick start (GitHub Actions, no install)

1. Click **Use this template → Create a new repository** and choose **Private**. Do not fork: a fork of a
   public repository is always public, and the bot commits the jobs it finds (and your profile) to your copy.
2. Run `python -m job_radar init` on your computer (see [For any career](#for-any-career-not-only-programmers)) or edit
   **`profile.yaml`** (your field, real skills, languages and target roles) and **`config.yaml`** (sources,
   filters, channels). [`examples/`](examples/) has complete setups for different careers and countries: nursing (Argentina), accounting (Chile), customer service (Mexico), backend/QA/security (Colombia), data (Brazil), frontend (Spain).
3. **Telegram**: talk to [@BotFather](https://t.me/BotFather) → `/newbot` → copy the token. Send any
   message to your bot, then open `https://api.telegram.org/bot<TOKEN>/getUpdates` to find your `chat.id`.
4. In your copy: **Settings → Secrets and variables → Actions → New repository secret**, for each channel you use:

   | Channel | Secrets |
   |---|---|
   | telegram | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` |
   | email | `SMTP_USER`, `SMTP_PASSWORD` ([Gmail app password](https://myaccount.google.com/apppasswords)), `EMAIL_TO` |
   | discord | `DISCORD_WEBHOOK_URL` |
   | slack | `SLACK_WEBHOOK_URL` |
   | webhook (n8n, Make, Zapier) | `WEBHOOK_URL`, optional `WEBHOOK_TOKEN` |

5. In the **Variables** tab of the same page create:
   - `JOB_RADAR_ENABLED` = `true` to turn on the scheduled search (without it the bot does not run by itself,
     so a public copy never publishes any data). Set it to `false` to pause, for example when you get hired.
   - `JOB_RADAR_EVERY_HOURS` = how often to search, in hours (default `6`; e.g. `10`).
6. **Actions → Job radar → Run workflow** to try it. After that it runs by itself.

**Running it from a public repository?** It works, and nothing personal ends up public: in a public
repository the workflow commits nothing (the list of jobs already sent is kept in the Actions cache), and the
log only shows totals. Keep your real profile out of the files too: paste your `profile.yaml` into the secret
`JOB_RADAR_PROFILE_YAML`, your `config.yaml` into `JOB_RADAR_CONFIG_YAML` and your CV as text into
`JOB_RADAR_CV` (with `cv_file: cv.md` in that profile). The web dashboard needs the private copy, since it
reads the jobs the bot commits.

Several people or profiles? One private copy each, or point the Actions variables `JOB_RADAR_CONFIG` and
`JOB_RADAR_PROFILE` at another folder in `examples/`.

## Install locally

Requires **Python 3.10+** and **Git**.

<details open>
<summary><b>Windows (PowerShell)</b></summary>

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
# open a new terminal so python and git are on PATH
git clone https://github.com/<your-user>/job-radar.git
cd job-radar
python -m venv .venv
.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements-dev.txt
$env:PYTHONPATH = "src"
python -m job_radar --dry-run -v
```
</details>

<details>
<summary><b>macOS (Terminal)</b></summary>

```bash
brew install python git              # needs Homebrew: https://brew.sh
git clone https://github.com/<your-user>/job-radar.git
cd job-radar
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
PYTHONPATH=src python -m job_radar --dry-run -v
```
</details>

<details>
<summary><b>Linux (Debian / Ubuntu)</b></summary>

```bash
sudo apt update && sudo apt install -y python3 python3-venv python3-pip git
git clone https://github.com/<your-user>/job-radar.git
cd job-radar
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
PYTHONPATH=src python -m job_radar --dry-run -v
```
Fedora: `sudo dnf install -y python3 git`. Arch: `sudo pacman -S python git`.
</details>

<details>
<summary><b>Docker (any OS)</b></summary>

```bash
docker run --rm -v "$PWD":/app -w /app -e PYTHONPATH=src python:3.12-slim \
  sh -c "pip install -q -r requirements.txt && python -m job_radar --dry-run -v"
```
</details>

Useful commands:

```bash
python -m job_radar --dry-run -v        # print the digest, send nothing
python -m job_radar --dry-run --json    # selected jobs as JSON
python -m job_radar                      # search, send and save (needs the channel secrets as env vars)
python -m pytest -q                      # tests
```

To run it on a schedule on your own machine instead of GitHub Actions, use cron (Linux/macOS:
`0 */6 * * * cd /path/to/job-radar && .venv/bin/python -m job_radar`) or Task Scheduler (Windows).

## Web dashboard (Vercel)

The bot writes the jobs that passed your filters to `web/jobs.json`; `web/` is a static page that shows
them sorted by priority, lets you set the status of each application (new, saved, applied, interview,
offer, rejected, discarded), a priority and notes.

1. Sign in to [Vercel](https://vercel.com) with GitHub → **Add New… → Project** → import your private copy.
2. **Root Directory: `web`**, Framework preset: **Other**, no build command → **Deploy**.
3. **Make it private:** Project → **Settings → Deployment Protection → Vercel Authentication → Require Log In
   → All Deployments → Save**. It is free on every plan. From then on only you (signed in to Vercel) can open
   the dashboard; anyone else gets the Vercel sign-in page, including for `jobs.json`.
4. Every run of the bot commits a new `web/jobs.json`, and Vercel redeploys by itself.

Your dashboard lives at `https://<your-project>.vercel.app`. Each person deploys their own copy to their own
Vercel account, with their own data. What is stored where:

| Data | Where | Who can see it |
|---|---|---|
| Jobs found, scores, skills (`web/jobs.json`) | your private repo and your Vercel deployment | only you, with Vercel Authentication on |
| Application status, notes, priority | `localStorage` of your browser | only that browser (use **Export / Import** to move it) |
| Your CV | `localStorage` of your browser, never uploaded | only that browser |

The page also sends `noindex` and a strict Content-Security-Policy.

## Tailor your CV to each job

**In the dashboard:** click **My CV** and drop your CV: **PDF, Word (.docx), image (PNG/JPG/WebP, read with
OCR), .txt, .md or .tex**, or paste it. The file is read inside your browser and never uploaded: the type
is checked by its first bytes, the limit is 10 MB, the parsers (pdf.js, mammoth, tesseract.js) are pinned
copies served from the same site, and a strict Content-Security-Policy blocks any other origin. Every job then shows its ATS match, and
**Tailor CV** opens the report, a tailored draft to copy or download, and a ready-made prompt for Claude
(or career-ops) that rewrites the bullets with the XYZ method without inventing anything.

**On the command line:**

```bash
# --cv accepts .md, .txt, .tex, .docx or .pdf (PDF needs: pip install pypdf)
# Tailor for the 5 best jobs found right now (drafts go to out/tailored/, which git ignores)
python -m job_radar tailor --cv cv.md --profile profile.yaml --config config.yaml --top 5

# Tailor for one posting you saved as text
python -m job_radar tailor --cv cv.md --posting posting.txt --title "QA Engineer" --company Acme --url https://...

# Optional: let Claude rewrite each draft (pip install anthropic; ant auth login or set ANTHROPIC_API_KEY)
python -m job_radar tailor --cv cv.md --top 5 --llm

# Optional: also queue the jobs in career-ops (appends to <dir>/data/pipeline.md)
python -m job_radar tailor --cv cv.md --top 5 --career-ops ../career-ops
```

Each job gets `NN-company-title.md` (the draft) and `NN-company-title.report.json` (score, keywords,
in CV / add / gaps, tips). See [docs/CV.md](docs/CV.md) for the XYZ, CAR and STAR methods.

## n8n

[`n8n/`](n8n/) has two importable workflows: a **receiver** (the bot posts the jobs to a webhook and n8n
forwards them to Telegram, Gmail, WhatsApp, Sheets…) and a **pure n8n version** with no Python.

## Add a company's career page

| If the URL is… | Add to `config.yaml` → `company_boards.boards` |
|---|---|
| `job-boards.greenhouse.io/COMPANY` or has `?gh_jid=` | `{provider: greenhouse, name: COMPANY}` |
| `jobs.lever.co/COMPANY` | `{provider: lever, name: COMPANY}` |
| `apply.workable.com/COMPANY` | `{provider: workable, name: COMPANY}` |

## Project layout

```
src/job_radar/
  sources/      freehire · workable_search · getonbrd · himalayas · jobgether · jobicy
                remoteok · weworkremotely · remotive · ats (Greenhouse/Ashby/Lever/Workable) · jobspy_source
  classify.py   work mode and languages with CEFR level
  geo.py        ISO country codes <-> names (en/es/pt)
  scoring.py    profile, 0-100 score, skills you have and skills missing
  filters.py    the rules in config.yaml
  tailor.py     keywords, ATS match, tailored CV, Claude rewrite
  pipeline.py   collect in parallel → dedupe → analyze → filter → rank
  digest.py     digest format and language (en/es/pt)
  dashboard.py  data for the web dashboard
  notify/       telegram · email · webhooks (discord, slack, n8n)
web/            static dashboard (Vercel)
n8n/            importable workflows
examples/       configurations per country and profile
docs/           CV guide: XYZ formula, STAR, ATS
```

## Responsible use

- Only public APIs and feeds. Some ask you to credit them and not to poll too often (Jobicy: at most
  once per hour; Remote OK: link back). Every job keeps the link to its source and the default schedule
  is every 6 hours.
- freehire is free for personal use; showing its data in your own product requires one of its paid plans.
- **job-radar never applies for you and never logs in to any job board**: you decide and you apply.

## How I built it

I started job-radar to find a job with my own CV without checking a thousand pages by hand, and then I wanted
it to work for anyone, whatever their career. I used Claude Code to help write it (that's why several commits
list it as co-author): I decided what to build and how it should work, and I reviewed and tested every change.
If something breaks or you have an idea, open an issue.

## Acknowledgements

job-radar is an original project, not a fork. It stands on the shoulders of:

- [pdf.js](https://github.com/mozilla/pdf.js) (Apache-2.0), [mammoth.js](https://github.com/mwilliamson/mammoth.js) (BSD-2) and [tesseract.js](https://github.com/naptha/tesseract.js) (Apache-2.0), vendored in `web/vendor/` to read CV files in the browser.
- [JobSpy](https://github.com/speedyapply/JobSpy) (MIT), used as an optional dependency for LinkedIn, Indeed, Glassdoor and Google Jobs.
- Exchange rates by [ExchangeRate-API](https://www.exchangerate-api.com) (free open access endpoint).
- The public APIs of freehire, Workable, Get on Board, Himalayas, Jobgether, Jobicy, Remote OK, We Work Remotely and Remotive.
- [career-ops](https://github.com/career-ops-hq/career-ops), whose idea of scoring jobs against your CV inspired the scoring step; for CV tailoring it is a great companion (see [docs/CV.md](docs/CV.md)). The
  ready-made company list `src/job_radar/company_lists/career-ops.yaml` comes from its `portals.example.yml` (MIT, © Santiago Fernández de Valderrama).

## Roadmap

- [x] Tailor the CV to each job (ATS keyword match, tailored draft, optional Claude rewrite, career-ops export).
- [ ] Export the tailored CV to an ATS-friendly PDF.
- [ ] Sync dashboard progress across devices (GitHub API or a small database).
- [ ] More sources with public APIs.

## License

[MIT](LICENSE)
