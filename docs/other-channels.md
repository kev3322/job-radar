# Other channels and advanced mode

The simplest way is the local PDF mode in the [README](../README.md). This is for people who prefer job-radar running
on GitHub Actions and notifying them on Telegram, email, Discord, Slack or n8n, with a web dashboard on Vercel.
It all still works; it's just not the recommended way to start.

## Quick start (GitHub Actions, no install)

1. Click **Use this template → Create a new repository** and choose **Private**. Do not fork: a fork of a
   public repository is always public, and the bot commits the jobs it finds (and your profile) to your copy.
2. Run `python -m job_radar init` on your computer (see [For any career](#for-any-career-not-only-programmers)) or edit
   **`profile.yaml`** (your field, real skills, languages and target roles) and **`config.yaml`** (sources,
   filters, channels). [`examples/`](../examples/) has complete setups for different careers and countries: nursing (Argentina), accounting (Chile), customer service (Mexico), backend/QA/security (Colombia), data (Brazil), frontend (Spain).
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


## n8n

[`n8n/`](../n8n/) has two importable workflows: a **receiver** (the bot posts the jobs to a webhook and n8n
forwards them to Telegram, Gmail, WhatsApp, Sheets…) and a **pure n8n version** with no Python.


## Add a company's career page

| If the URL is… | Add to `config.yaml` → `company_boards.boards` |
|---|---|
| `job-boards.greenhouse.io/COMPANY` or has `?gh_jid=` | `{provider: greenhouse, name: COMPANY}` |
| `jobs.lever.co/COMPANY` | `{provider: lever, name: COMPANY}` |
| `apply.workable.com/COMPANY` | `{provider: workable, name: COMPANY}` |

