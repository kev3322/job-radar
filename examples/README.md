# Configuration examples

Copy the folder closest to you to the repository root (or point the GitHub Actions variables
`JOB_RADAR_CONFIG` and `JOB_RADAR_PROFILE` at it) and adjust it.

| Folder | Career | Where |
|---|---|---|
| `nursing-argentina/` | Nurse / nursing technician (field `health`), digest in Spanish | Argentina: on-site/hybrid in Buenos Aires |
| `accounting-chile/` | Accounting assistant (field `finance_accounting`), English B1 | Chile: hybrid in Santiago or remote |
| `customer-service-mexico/` | Customer support and sales (`customer_service`, `sales_marketing`), English B2, min 800 USD/mo | Mexico: remote only |
| `backend-qa-security-colombia/` | Junior backend + QA + web security (field `tech`), English B2 | Colombia: on-site/hybrid in Bogotá or Medellín, remote LatAm or worldwide |
| `data-brazil/` | Data analyst, native Portuguese, English B1, digest in Portuguese | Brazil: São Paulo or remote LatAm |
| `frontend-spain/` | React frontend, English C1, digest in Spanish | Spain: hybrid in Madrid/Barcelona, remote EU |

The first three were generated with the setup wizard from their `answers.json`, e.g.
`python -m job_radar init --answers examples/accounting-chile/answers.json --profile p.yaml --config c.yaml`.
Your career or country is not here? Run `python -m job_radar init` and answer the questions.

