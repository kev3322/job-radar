# CLAUDE.md · job-radar

Notes for AI assistants (and humans) continuing work on this repo.

## What it is
Job alerts for any country/role/language. Python package in `src/job_radar/`: sources (11, queried in
parallel) → dedupe → analyze (work mode, required languages with CEFR, salary→USD) → score vs
`profile.yaml` → filters in `config.yaml` → digest to Telegram/email/Discord/Slack/webhook (n8n).
`web/` is a static dashboard (Vercel, Root Directory = `web`) reading `web/jobs.json`, written by the bot.
GitHub Actions `.github/workflows/radar.yml` runs every 6 h and commits `data/seen.json` + `web/jobs.json`.

## Conventions
- Everything in English (code, docs, commits). Digest UI supports en/es/pt.
- Only public APIs/feeds. Never auto-apply, never log in to job boards.
- Modalities: `remote | hybrid | onsite | unknown`. Skill levels: `strong | medium | basic`.
- Tests: `PYTHONPATH=src python -m pytest -q` (must stay green). New source = parser + test with the real API shape + entry in `pipeline.SOURCES` + config docs.
- Channels without secrets are skipped with a warning (not an error).

## Owner decisions (kev3322)
- Own project (not a fork); credit JobSpy and career-ops in README Acknowledgements.
- Global and configurable: no country hard-coded. Owner's personal setup: `examples/backend-qa-security-peru/`
  (use Actions variables `JOB_RADAR_CONFIG` / `JOB_RADAR_PROFILE`).
- Dashboard: one deploy per user (their fork, their Vercel), progress in browser localStorage.
  A central multi-user site (auth + DB) is on the roadmap, not built.

## Status (2026-12-09)
- Repo private at github.com/kev3322/job-radar; CI Tests green.
- Vercel: project `job-radar-web` (team KevinCode, Hobby), Root Directory `web`, preset Other,
  live at https://job-radar-web-sigma.vercel.app (auto-redeploys on push to main).

## In progress (2026-12-09, owner request)
- CV tailoring inside job-radar (career-ops style): per job, ATS keyword match score, keywords the
  employer asks for that are missing/under-emphasised in the CV, and a tailored CV draft (XYZ/CAR/STAR
  bullets, never invent experience). Optional LLM rewrite via `ANTHROPIC_API_KEY`; works without it.
  career-ops itself is a Claude Code agent (no API) -> interoperate (export jobs/CV in its format), don't vendor it.
- ParakeetAI: no public API (live interview copilot) -> not integrated; document alternatives instead.
- Dashboard: "Apply" opens a new tab; "Applied" must be undoable; more professional look.
- Telegram: owner opened Telegram Web in the built-in browser. Claude may create the bot only with the
  owner's explicit yes; the owner pastes the token into GitHub secrets himself (never Claude).

## Next
1. Owner: create Telegram bot (@BotFather), add `TELEGRAM_BOT_TOKEN`/`TELEGRAM_CHAT_ID` secrets, set the Actions variables, run the workflow once.
2. Make the repo public when the owner confirms.
3. Roadmap: CV tailoring (career-ops / Claude skills), sync dashboard progress across devices, more sources.
