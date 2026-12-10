# Tailoring your CV to each job

For every job, job-radar tells you which of the requested skills you already have and which are
missing. This guide sums up how to use that list to tailor your CV **without making anything up**.

## 1. Write achievements, not duties

| Method | Structure | Example |
|---|---|---|
| **XYZ** (Google) | Accomplished **X**, as measured by **Y**, by doing **Z** | Cut critical-incident resolution time by 23 % (X, Y) by isolating root causes and coordinating fixes with the dev team (Z). |
| **CAR** | Challenge → Action → Result | With 30 integrations failing in staging (C), I tested every endpoint with Postman and cURL (A) and kept those failures out of production (R). |
| **STAR** | Situation → Task → Action → Result | Best for **interviews**: turn each XYZ bullet into a 1–2 minute STAR story. |

Rules of thumb: start each bullet with a past-tense verb, add a number whenever it is real, one
achievement per line.

## 2. Get through the ATS

- One column, no tables, icons, photos or text inside images; standard fonts; PDF with selectable text.
- Plain section titles: *Experience*, *Education*, *Skills*.
- Use **the same words as the posting** when they are true: if it says "REST APIs" and you wrote "web services", change it.
- Skills under "📌 Missing / highlight":
  - You have it but it is not in your CV → add it where you used it (in an achievement, not only in the skills list).
  - You do not have it → leave it out. It is a hint of what to learn, or that the job is not for you.

The ATS is only the first filter: then a person reads your CV, and then comes the interview. Nothing
guarantees an interview, but an honest, tailored CV gets many more replies.

## 3. job-radar does the first pass for you

job-radar never rewrites your CV: everyone keeps their own format. It tells you what to change:

- In the jobs PDF, each job lists what to **add** to your CV (skills in your profile that your CV doesn't
  mention) and what to **move up** (already in your CV, but the job asks for it first).
- `job-radar tailor --cv <your CV> --top 5` (or `--posting job.txt`) writes one checklist per job to
  `out/cv-suggestions/`: your ATS keyword match, what to add (only if true), what to move up and the CV line
  where it is today, what you don't have (never claim it) and what to put in your headline.

If you want the finished, tailored CV as a PDF, use career-ops (below).

## 4. Tools to go further

| Tool | What it does |
|---|---|
| [career-ops](https://github.com/career-ops-hq/career-ops) | Open-source agent: scores jobs against your CV and generates a tailored ATS CV and cover letter. |
| [ResumeSkills](https://github.com/paramchoudhary/resumeskills) | Claude skills: `resume-ats-optimizer`, `job-description-analyzer`, `interview-prep-generator` (STAR)… |
| [skills.sh](https://skills.sh) / [skillsmp.com](https://skillsmp.com) | Claude skill directories; search for "resume" or "ATS". |
| [freehire MCP](https://freehire.me/mcp) | Job search and CV tailoring as MCP tools for Claude. |

**About ParakeetAI:** it is a live interview copilot, not a CV tool, and it has no public API, so
job-radar does not connect to it. Most "resume score" sites (Jobscan, Resume Worded, Teal…) also have no
free public API; paste your CV into them by hand if you want a second opinion.

### Using career-ops together with job-radar

career-ops runs inside an AI coding CLI (Claude Code, Codex, Gemini CLI…), so it has no API to call.
The two tools fit together like this: job-radar finds and scores jobs every few hours, then
`job-radar tailor --top 5 --career-ops <career-ops folder>` appends those jobs to career-ops' inbox
(`data/pipeline.md`), and career-ops evaluates them in depth and generates the PDF CV and cover letter.
