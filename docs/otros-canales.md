# Otros canales y modo avanzado

Lo más simple es el modo local con PDF del [README](../README.es.md). Esto es para quien prefiere que job-radar corra
en GitHub Actions y le avise por Telegram, correo, Discord, Slack o n8n, con un dashboard web en Vercel.
Todo sigue funcionando; solo no es el camino recomendado para empezar.

## Inicio rápido (GitHub Actions, sin instalar nada)

1. Haz clic en **Use this template → Create a new repository** y elige **Private**. No hagas fork: un fork
   de un repositorio público siempre es público, y el bot guarda en tu copia las ofertas que encuentra (y tu perfil).
2. Ejecuta `python -m job_radar init` en tu computadora (ver [Para cualquier carrera](../README.es.md#para-cualquier-carrera)) o edita
   **`profile.yaml`** (tu rubro, skills reales, idiomas y puestos que buscas) y **`config.yaml`** (fuentes,
   filtros, canales). En [`examples/`](../examples/) hay configuraciones completas para distintas carreras y países: enfermería (Argentina), contabilidad (Chile), atención al cliente (México), backend/QA/seguridad (Colombia), datos (Brasil), frontend (España).
3. **Telegram**: habla con [@BotFather](https://t.me/BotFather) → `/newbot` → copia el token. Escríbele
   cualquier mensaje a tu bot y abre `https://api.telegram.org/bot<TOKEN>/getUpdates` para ver tu `chat.id`.
4. En tu copia: **Settings → Secrets and variables → Actions → New repository secret**, por cada canal que uses:

   | Canal | Secretos |
   |---|---|
   | telegram | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` |
   | email | `SMTP_USER`, `SMTP_PASSWORD` ([contraseña de aplicación de Gmail](https://myaccount.google.com/apppasswords)), `EMAIL_TO` |
   | discord | `DISCORD_WEBHOOK_URL` |
   | slack | `SLACK_WEBHOOK_URL` |
   | webhook (n8n, Make, Zapier) | `WEBHOOK_URL`, opcional `WEBHOOK_TOKEN` |

5. En la pestaña **Variables** del mismo lugar crea:
   - `JOB_RADAR_ENABLED` = `true` para activar la búsqueda automática (sin esa variable el bot no corre solo,
     así una copia pública nunca publica datos). Ponla en `false` para pausar, por ejemplo cuando te contraten.
   - `JOB_RADAR_EVERY_HOURS` = cada cuántas horas buscar (por defecto `6`; por ejemplo `10`).
6. **Actions → Job radar → Run workflow** para probarlo. Después corre solo.

¿Varias personas o perfiles? Una copia privada por persona, o apunta las variables de Actions
`JOB_RADAR_CONFIG` y `JOB_RADAR_PROFILE` a otra carpeta de `examples/`.

**¿Lo corres desde un repositorio público?** Funciona y nada personal queda público: en un repo público el
workflow no hace commits (la lista de ofertas ya enviadas se guarda en la caché de Actions) y el log solo
muestra totales. Saca también tu perfil real de los archivos: pega tu `profile.yaml` en el secreto
`JOB_RADAR_PROFILE_YAML`, tu `config.yaml` en `JOB_RADAR_CONFIG_YAML` y tu CV en texto en `JOB_RADAR_CV`
(con `cv_file: cv.md` en ese perfil). El dashboard web necesita la copia privada, porque lee las ofertas que
el bot guarda con commits.


## Instalar en tu computadora

Necesitas **Python 3.10+** y **Git**.

<details open>
<summary><b>Windows (PowerShell)</b></summary>

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
# abre una terminal nueva para que python y git estén en el PATH
git clone https://github.com/<tu-usuario>/job-radar.git
cd job-radar
python -m venv .venv
.venv\Scripts\Activate.ps1          # si está bloqueado: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements-dev.txt
$env:PYTHONPATH = "src"
python -m job_radar --dry-run -v
```
</details>

<details>
<summary><b>macOS (Terminal)</b></summary>

```bash
brew install python git              # necesita Homebrew: https://brew.sh
git clone https://github.com/<tu-usuario>/job-radar.git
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
git clone https://github.com/<tu-usuario>/job-radar.git
cd job-radar
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
PYTHONPATH=src python -m job_radar --dry-run -v
```
Fedora: `sudo dnf install -y python3 git`. Arch: `sudo pacman -S python git`.
</details>

<details>
<summary><b>Docker (cualquier sistema)</b></summary>

```bash
docker run --rm -v "$PWD":/app -w /app -e PYTHONPATH=src python:3.12-slim \
  sh -c "pip install -q -r requirements.txt && python -m job_radar --dry-run -v"
```
</details>

Comandos útiles:

```bash
python -m job_radar --dry-run -v        # muestra el resumen, no envía nada
python -m job_radar --dry-run --json    # ofertas seleccionadas en JSON
python -m job_radar                      # busca, envía y guarda (necesita los secretos como variables de entorno)
python -m pytest -q                      # tests
```

Para que corra en tu propia máquina en vez de GitHub Actions usa cron (Linux/macOS:
`0 */6 * * * cd /ruta/a/job-radar && .venv/bin/python -m job_radar`) o el Programador de tareas (Windows).


## Dashboard web (Vercel)

El bot escribe en `web/jobs.json` las ofertas que pasaron tus filtros; `web/` es una página estática que
las muestra por prioridad y te deja marcar el estado de cada postulación (nueva, guardada, postulé,
entrevista, oferta, rechazada, descartada), una prioridad y notas. Está en inglés, español y portugués.

1. Entra a [Vercel](https://vercel.com) con GitHub → **Add New… → Project** → importa tu copia privada.
2. **Root Directory: `web`**, Framework preset: **Other**, sin comando de build → **Deploy**.
3. **Hazlo privado:** Project → **Settings → Deployment Protection → Vercel Authentication → Require Log In
   → All Deployments → Save**. Es gratis en todos los planes. Desde ahí solo tú (con tu sesión de Vercel)
   puedes abrir el dashboard; cualquier otra persona ve la página de login de Vercel, también para `jobs.json`.
4. Cada vez que corre el bot guarda un `web/jobs.json` nuevo y Vercel se actualiza solo.

Tu dashboard queda en `https://<tu-proyecto>.vercel.app`. Cada persona lo publica en su propia cuenta de
Vercel, con sus propios datos. Qué se guarda y dónde:

| Dato | Dónde | Quién lo ve |
|---|---|---|
| Ofertas encontradas, puntajes, skills (`web/jobs.json`) | tu repo privado y tu proyecto de Vercel | solo tú, con Vercel Authentication activado |
| Estado de postulaciones, notas, prioridad | `localStorage` de tu navegador | solo ese navegador (usa **Exportar / Importar** para moverlo) |
| Tu CV | `localStorage` de tu navegador, nunca se sube | solo ese navegador |

La página además envía `noindex` y una Content-Security-Policy estricta.


## n8n

[`n8n/`](../n8n/) tiene dos flujos para importar: un **receptor** (el bot envía las ofertas a un webhook y n8n
las reparte a Telegram, Gmail, WhatsApp, Sheets…) y una **versión 100 % n8n** sin Python.


## Agregar la página de empleo de una empresa

| Si la URL es… | Agrega en `config.yaml` → `company_boards.boards` |
|---|---|
| `job-boards.greenhouse.io/EMPRESA` o tiene `?gh_jid=` | `{provider: greenhouse, name: EMPRESA}` |
| `jobs.lever.co/EMPRESA` | `{provider: lever, name: EMPRESA}` |
| `apply.workable.com/EMPRESA` | `{provider: workable, name: EMPRESA}` |

