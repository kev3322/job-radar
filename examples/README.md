# Configuration examples

Copy the folder closest to you to the repository root (or point the GitHub Actions variables
`JOB_RADAR_CONFIG` and `JOB_RADAR_PROFILE` at it) and adjust it.

| Folder | Profile | Where |
|---|---|---|
| `backend-qa-security-peru/` | Junior backend + QA + web security, English B2, digest in Spanish | Peru: on-site/hybrid in Lima, remote LatAm or worldwide |
| `frontend-spain/` | React frontend, English C1, digest in Spanish | Spain: hybrid in Madrid/Barcelona, remote EU |
| `data-brazil/` | Data analyst, native Portuguese, English B1, digest in Portuguese | Brazil: São Paulo or remote LatAm |
| `nursing-peru/` | Nurse / nursing technician (field `health`), native Spanish, digest in Spanish | Peru: on-site/hybrid in Lima |
| `customer-service-mexico/` | Customer support and sales (fields `customer_service`, `sales_marketing`), English B2, min 800 USD/mo | Mexico: remote only |

The last two were generated with the setup wizard from their `answers.json`:
`python -m job_radar init --answers examples/nursing-peru/answers.json --profile p.yaml --config c.yaml`.
