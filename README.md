# 🔎 job-radar

**English** · [Español](README.es.md)

**Jobs for you, whatever your career, in a PDF that lands on your computer by itself.**

You give it your CV and what you're looking for. Every so often job-radar checks several job boards, keeps the
jobs that fit and drops a PDF in the folder you choose: every job with its Apply link, how well you fit, the %
of keywords your CV already has and what you're missing. No email, no passwords, no accounts.

![The setup assistant](docs/img/asistente.png)

## Install

**Windows**

1. At the top of this page: green **Code** button → **Download ZIP**. Unzip it anywhere.
2. Open the folder and double-click **`instalar.bat`**. If Python is missing it installs it (only once).
3. The assistant opens in your browser. Answer five steps and you're done.

**Mac or Linux**

```bash
git clone https://github.com/kev3322/job-radar.git
cd job-radar
bash instalar.sh            # or: bash instalar.sh --terminal  (to answer in the terminal instead)
```

The assistant runs only on your computer (it's not a website). It has a dark mode and speaks English and
Spanish. If you prefer the terminal, `--terminal` asks the same questions there.

## What it asks

1. **Your CV** (PDF, Word, image or text). It reads it to guess your field and skills. Optional.
2. **What you want**: job titles in your own words (it suggests names as you type and warns you when
   something looks misspelled, like "nurese"), your skills, level and languages. The field is optional:
   it guesses it from your CV and job titles.
3. **Preferences**: countries or regions in order (type "p" and you get Panama, Paraguay, Peru…), work mode
   in order (remote, hybrid, on-site), where you live, a minimum pay in USD per month and whether jobs paid
   in dollars should go up.
4. **Delivery**: the PDF folder, when to search (every X hours or at fixed times like 08:00 and 18:00) and
   whether you want a notification when a new PDF is ready.
5. **Done**: saves everything, schedules the search and, if you want, searches right away.

**Priorities are not filters.** Minimum pay and work mode filter. Countries, language and dollars only
**sort**: a job from a country you didn't pick still shows up, lower down.

## What each PDF has

![PDF example](docs/img/pdf-ejemplo.png)

- A cover with your filters, your priorities and a summary table. Every job title is a link.
- One card per job: company, work mode, place, salary in USD, required languages, **Match** (how well it fits
  your profile, 1 to 100), **CV** (% of the job's keywords your CV mentions), what you have, what you lack and
  the Apply link.
- It never repeats a job: it remembers what it already sent, even if the job shows up again on another board.

If your computer was off at the scheduled time, it searches as soon as you turn it on.

## For any career

job-radar doesn't assume you code. It searches with the job titles you type, so it works for any career.
It also has English, Spanish and Portuguese vocabulary for 17 fields, which makes scoring sharper: tech,
health, psychology, sales and marketing, customer service, finance and accounting, admin and HR, education,
social work, logistics and transport, hospitality and retail, civil engineering and construction, industrial
engineering, agriculture and veterinary, science and lab, design and legal. If yours isn't there, pick
"Other" and it works just the same with your job titles.

The field doesn't decide remote or on-site: you choose that separately. A nurse can ask for remote and get
whatever remote jobs exist (telehealth, medical auditing), or on-site and get the ones in their city.

I tested it with two made-up people, with real searches:

| Person (fictional) | Setup | Result |
|---|---|---|
| Diego, accountant in Chile | terminal mode, remote or hybrid, min 1200 USD | **20 jobs** (Accounting Analyst, General Accountant…) from LinkedIn, Indeed and Jobgether |
| Valeria, nurse in Argentina | browser assistant, on-site first | 0 jobs from a GitHub server: Indeed blocks those servers, and the remote nursing jobs wanted fluent English or were US-only. From a home PC Indeed usually answers |

For on-site jobs outside tech the most useful source is Indeed (through JobSpy), so it works best running on
your own computer, which is exactly what it's made for.

## Change something, pause or remove it

- **Change your answers:** open `instalar.bat` (or `bash instalar.sh`) again.
- **Got hired?** Set `paused: true` in `config.yaml`, or `pause_until: 2027-03-01`.
- **Stop the automatic search:** `.venv\Scripts\python -m job_radar unschedule`
  (Mac/Linux: `.venv/bin/python -m job_radar unschedule`).
- Everything you choose is in `profile.yaml` and `config.yaml`, with comments, if you'd rather edit by hand.

## Improve your CV with career-ops (optional)

[career-ops](https://github.com/career-ops-hq/career-ops) (MIT, by [@santifer](https://github.com/santifer))
is an AI assistant that helps you create or improve your CV by chatting, evaluate jobs and tailor your CV to
each one. The assistant's first step has a button that explains it and how to install it:

```bash
npx @santifer/career-ops init
cd career-ops
claude      # or the AI app you use in the terminal
```

You need [Node.js](https://nodejs.org) and an AI app for the terminal. With your improved CV, open the job-radar
assistant again and pick it: your CV % goes up because your CV now says what you can do.

## What to change in your CV for each job

job-radar doesn't build a new CV for you: everyone has their own format. It tells you what to change. In the
jobs PDF, each job shows what to **add** to your CV (things you know but didn't write) and what to **move up**
(already there, but the job asks for it first). For a closer look:

```bash
.venv/bin/python -m job_radar tailor --cv data/my_cv.pdf --top 5        # Windows: .venv\Scripts\python ...
```

For the top 5 jobs it writes a checklist to `out/cv-suggestions/`: what to add (only if true), what to move
up and which line of your CV has it today, what you don't have (so you don't make it up) and what to put in
your headline. If you want the finished CV as a PDF, career-ops does that. More in [docs/CV.md](docs/CV.md).

## Where the jobs come from

Only public APIs and feeds: [freehire](https://freehire.me), [Workable](https://jobs.workable.com),
[Get on Board](https://www.getonbrd.com), [Himalayas](https://himalayas.app), [Jobgether](https://jobgether.com),
[Jobicy](https://jobicy.com), [Remote OK](https://remoteok.com), [We Work Remotely](https://weworkremotely.com),
[Remotive](https://remotive.com), company pages on Greenhouse, Ashby, Lever and Workable (including ~90 companies
from the career-ops list) and, with [JobSpy](https://github.com/speedyapply/JobSpy), LinkedIn, Indeed, Glassdoor
and Google Jobs. Boards that post almost only tech jobs are skipped if your field is another one.

## For developers

```bash
pip install -e . -r requirements-dev.txt
python -m pytest -q
python -m job_radar --dry-run -v      # searches and prints, saves nothing
```

The code is in `src/job_radar/`: `sources/` (one per job board), `pipeline.py` (collect, dedupe, analyze,
filter, sort), `priorities.py`, `report_pdf.py`, `wizard.py` + `webapp.py` + `webui/` (the assistant),
`local.py` (scheduling on Windows, Mac and Linux). There are examples per career and country in [`examples/`](examples/).

## Responsible use

- Only public APIs and feeds. Some ask you to credit them and not to poll too often (Jobicy: at most
  once per hour; Remote OK: link back). Every job keeps the link to its source and the default schedule
  is every 10 hours.
- freehire is free for personal use; showing its data in your own product requires one of its paid plans.
- **job-radar never applies for you and never logs in to any job board**: you decide and you apply.

## How I built it

I started job-radar to find a job with my own CV without checking a thousand pages by hand, and then I wanted
it to work for anyone, whatever their career. I used Claude Code to help write it (that's why several commits
list it as co-author): I decided what to build and how it should work, and I reviewed and tested every change.
If something breaks or you have an idea, open an issue.

## Acknowledgements

job-radar is an original project, not a fork. It stands on the shoulders of:

- [JobSpy](https://github.com/speedyapply/JobSpy) (MIT), used as an optional dependency for LinkedIn, Indeed, Glassdoor and Google Jobs.
- Exchange rates by [ExchangeRate-API](https://www.exchangerate-api.com) (free open access endpoint).
- The public APIs of freehire, Workable, Get on Board, Himalayas, Jobgether, Jobicy, Remote OK, We Work Remotely and Remotive.
- [career-ops](https://github.com/career-ops-hq/career-ops), whose idea of scoring jobs against your CV inspired the scoring step; for CV tailoring it is a great companion (see [docs/CV.md](docs/CV.md)). The
  ready-made company list `src/job_radar/company_lists/career-ops.yaml` comes from its `portals.example.yml` (MIT, © Santiago Fernández de Valderrama).

## Roadmap

- [x] CV suggestions per job (ATS keyword match, what to add, what to move up, what you lack, career-ops export).
- [x] Job titles with autocomplete and typo warnings.
- [ ] More sources with public APIs.

## License

[MIT](LICENSE)
