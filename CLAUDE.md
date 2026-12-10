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
- Global and configurable: no country hard-coded. No owner-specific data anywhere in the repo (owner, 2026-12-09):
  examples cover several LATAM countries and careers, never Peru/Lima/Huancayo. Owner declined a private instance
  repo: he runs from the public job-radar itself.
- Dashboard: one deploy per user (their fork, their Vercel), progress in browser localStorage.
  A central multi-user site (auth + DB) is on the roadmap, not built.

## Status (2026-12-09)
- Repo PUBLIC + template at github.com/kev3322/job-radar since 2026-12-09 (owner did it; history audited: no
  secrets, no PII, seen.json empty, jobs.json never committed). Examples are generic (no owner data).
- Vercel: project `job-radar-web` (team KevinCode, Hobby), Root Directory `web`, preset Other,
  live at https://job-radar-web-sigma.vercel.app (auto-redeploys on push to main).
  Deployment Protection = Vercel Authentication, **All Deployments** (set 2026-12-09, owner asked for privacy):
  anonymous requests are redirected to Vercel login. Docs tell every user to do the same and to create their
  copy with "Use this template" as **Private** (a fork of a public repo is public and would leak jobs.json).

## Done 2026-12-09 (owner requests)
- CV tailoring: `src/job_radar/tailor.py` (job_keywords, ats_report, tailor_markdown, llm_tailor with
  claude-opus-5-5 + server-side fallbacks, career_ops_pipeline_lines) + `job-radar tailor` subcommand
  (`--posting` or `--top N`, `--llm`, `--career-ops DIR`). jobs.json now has per-job `keywords` and a
  top-level `vocab` (aliases) so the dashboard can match the CV in the browser. Never invent experience.
  career-ops has no API -> we append to its `data/pipeline.md`. Tests in tests/test_tailor.py.
- ParakeetAI: no public API (live interview copilot) -> not integrated; document alternatives instead.
- Dashboard redesigned: Apply is a real `target=_blank` link and only *asks* "did you apply?"; every status
  change shows an Undo toast; "My CV" (localStorage only, never uploaded) -> ATS % per job + Tailor CV modal
  (report, draft .md, copy-prompt for Claude). The JS port mirrors tailor.py; keep them in sync.
- Telegram: owner opened Telegram Web in the built-in browser. Claude may create the bot only with the
  owner's explicit yes; the owner pastes the token into GitHub secrets himself (never Claude).

- CV files (owner request): dashboard reads PDF (pdf.js), .docx (mammoth -> DOMParser), images (tesseract.js
  OCR eng/spa/por) and text in `web/cvfile.js`, all local; magic-byte check, 10 MB cap, vendored parsers in
  `web/vendor/` (pinned: pdfjs-dist 6.5.438, mammoth 1.13.1, tesseract.js 7.0.0), strict CSP in vercel.json
  (script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'). JS moved out of index.html into app.js for CSP.
  CLI `read_cv` handles .docx (stdlib) and .pdf (optional pypdf). Undo is now persistent per card (`prev`).
- Demo data links only to job-board home pages on purpose; real jobs.json has full posting URLs.

- Flow agreed with owner: career-ops first (improve cv.md) -> job-radar uses `cv_file` -> ATS % per job in
  every notification (`Job.ats_score`, `Job.cv_add`) -> tailor/apply -> pause when hired. README(s) have a
  "Recommended flow" section crediting career-ops (link + author). Two numbers: match score (profile.yaml)
  vs CV % (ATS keywords in the CV text).
- Schedule: workflow wakes hourly; "Is it time?" step runs only if `vars.JOB_RADAR_EVERY_HOURS` (default 6)
  passed since `data/last_run`. Pause: `JOB_RADAR_ENABLED=false`, `paused`, `pause_until`, or env JOB_RADAR_PAUSED.
- Owner asked (2026-12-09) not to touch the Vercel project yet. README.es.md is the full Spanish README.

- Messages (owner asked for prettier, structured output): `fx.py` live rates (open.er-api.com, fallback
  `fx_to_usd`, `fx_live: false` to disable); salaries shown with ≈USD/month; Telegram = card per job +
  inline URL "Apply" buttons (`digest.build_telegram`); email = summary table + cards + Apply / Tailor CV
  (`dashboard_url`) buttons, email-safe inline styles. Preview: /mnt/project-files/job-radar/previews/.
- Honest gaps told to owner: never run end-to-end in Actions yet; setup wizard for non-programmers;
  interactive Telegram buttons (save/discard) need a server -> later.

- Any career (owner asked: not everyone is a programmer): `fields.py` (12 fields, es/en/pt vocab, example roles,
  `tech_boards` flag, `guess_fields` from CV, WWR categories). `profile.fields` (default tech = old behaviour);
  queries come from `config.search_terms` or `profile.target_roles` (`pipeline.with_search_terms`), nothing
  hard-coded; tech-only boards skipped for non-tech fields unless `enabled: true`. Setup wizard `job-radar init`
  (`init.py`, en/es/pt, `--answers` JSON for tests). Examples nursing-argentina, accounting-chile, customer-service-mexico. tests/test_fields.py.

- Public-repo mode (owner runs from the public repo): radar.yml detects visibility via `gh api`; public = no
  commits, seen.json/last_run in actions/cache, log shows only totals; secrets JOB_RADAR_PROFILE_YAML /
  JOB_RADAR_CONFIG_YAML / JOB_RADAR_CV override the files. Dashboard data only in private copies.

- career-ops company list (owner asked): `company_lists/career-ops.yaml` = 90 enabled companies with public
  Greenhouse/Ashby/Lever/Workable APIs from career-ops portals.example.yml v1.41.0 (MIT notice in the file header).
  `company_boards: {lists: [career-ops]}`; new Ashby provider; boards fetched in parallel. init enables it for tech only.

- Local mode for anyone (owner plan, 2026-12-10): `instalar.bat` / `instalar.sh` -> .venv -> `job-radar setup`
  (local web page on 127.0.0.1 with a token: `webapp.py` + `webui/` (design "steps on the side", dark mode, ES/EN), or `--terminal`; logic in `wizard.py`). Writes profile/config with
  `channels: [pdf]`, `pdf_folder`, `notify`, `priorities`, `timezone: local`; schedules an hourly wake
  (schtasks/launchd/cron) that runs `--every N` or `--at 08:00,18:00` (`local.py`, catches up after sleep).
  `report_pdf.py` (fpdf2, Latin-1 `clean()`) = cover + summary + clickable cards; `notify/desktop.py` toasts.
  Priorities ORDER (60 % match + 40 % priority), only min salary filters. `careerops.py` = info screen with live
  stars + `npx @santifer/career-ops init`. No email/password/token in local mode.
- Owner asked: README changes are committed under his name (kev32 noreply), written in his voice, no Claude trailer.

## Next
1. Owner: create Telegram bot (@BotFather), add `TELEGRAM_BOT_TOKEN`/`TELEGRAM_CHAT_ID` secrets, set the Actions variables, run the workflow once.
3. Roadmap: PDF export of the tailored CV, sync dashboard progress/CV across devices, more sources.
