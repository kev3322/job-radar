# CLAUDE.md · job-radar

Notes for AI assistants (and humans) continuing work on this repo.

## What it is
Job alerts for any career/country/language, run **locally** on the user's computer. Python package in
`src/job_radar/`: sources (queried in parallel) → dedupe (`source:id` + same title|company across boards) →
analyze (work mode, required languages with CEFR, salary→USD) → score vs `profile.yaml` → filters + priorities in
`config.yaml` → a PDF report in a folder (`report_pdf.py`, fpdf2) + a desktop toast (`notify/desktop.py`).
The only channel is `pdf`. CI: `.github/workflows/tests.yml` (tests only).

## Conventions
- Everything in English (code, docs). README.es.md is the full Spanish README; UI supports en/es/pt.
- Only public APIs/feeds. Never auto-apply, never log in to job boards.
- Modalities: `remote | hybrid | onsite | unknown`. Skill levels: `strong | medium | basic`.
- Tests: `PYTHONPATH=src python -m pytest -q` (must stay green). New source = parser + test with the real API
  shape + entry in `pipeline.SOURCES` + config docs.

## Owner decisions (kev3322)
- Own project (not a fork); credit JobSpy and career-ops in README Acknowledgements.
- Global and configurable: no country hard-coded. No owner-specific data anywhere in the repo: examples cover
  several LATAM countries and careers, never Peru/Lima/Huancayo. Repo is PUBLIC + template.
- README changes, deletions and small updates are committed **as the owner** (`kev32
  <139300181+kev3322@users.noreply.github.com>`), written in his voice, with no Claude trailer.
- 2026-12-10: removed everything not used by local mode: Telegram/email/Discord/Slack/webhook channels, n8n
  flows, the Vercel web dashboard (`web/`), the scheduled `radar.yml` workflow, `job-radar init`, `.env` handling
  and `data/` in git (it is now ignored: seen.json + copied CV live there locally).
  The Vercel project `job-radar-web` will fail to deploy; the owner deletes it himself.

## Local mode
- `instalar.bat` / `instalar.sh` -> .venv -> `job-radar setup`: local web page on 127.0.0.1 with a token
  (`webapp.py` + `webui/`, "steps on the side", dark mode, ES/EN), or `--terminal`; logic in `wizard.py`,
  YAML building in `init.py`. Writes profile/config with `channels: [pdf]`, `pdf_folder`, `notify`, `priorities`,
  `timezone: local`; schedules an hourly wake (schtasks/launchd/cron) that runs `--every N` or `--at 08:00,18:00`
  (`local.py`, catches up after sleep).
- Priorities ORDER (60 % match + 40 % priority), only min salary filters. `careerops.py` = info screen with live
  stars + `npx @santifer/career-ops init`. No email/password/token anywhere.
- `--dry-run` prints a text preview (`digest.preview`) and marks nothing as seen.
- CV: `cv_file` -> ATS % per job (`Job.ats_score`, `Job.cv_add`); `job-radar tailor` (`tailor.py`, optional LLM
  rewrite with claude-opus-5-5). Never invent experience. career-ops has no API -> append to its `data/pipeline.md`.
- `fields.py`: 12 fields with es/en/pt vocab; tech-only boards skipped for non-tech fields.
- `company_lists/career-ops.yaml` = 90 companies with public Greenhouse/Ashby/Lever/Workable APIs (MIT notice).

## Next
- Verify on-site/Indeed searches from a home PC (Indeed returns 429 to cloud IPs).
- Roadmap: PDF export of the tailored CV, more sources.
