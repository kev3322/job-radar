# 🔎 job-radar

[English](README.md) · **Español**

**Alertas de empleo para cualquier país, rol e idioma, con un puntaje según tu perfil.**

Cada pocas horas job-radar busca en **11 fuentes de empleo a la vez**, descarta las ofertas que no te
sirven (modalidad, ubicación, sueldo, idiomas, seniority) y te envía las mejores, ordenadas por qué tanto
encajan contigo, a **Telegram, correo, Discord, Slack o n8n** (y desde n8n a WhatsApp, Google Sheets,
Notion…). Un **dashboard web** que puedes publicar gratis en Vercel te permite seguir cada postulación.

En cada oferta te dice **qué skills de las que piden ya tienes** y **cuáles te faltan**, y te ayuda a
**adaptar tu CV** a esa oferta sin inventar nada.

Funciona gratis en **GitHub Actions**: no necesitas servidor.

```
🔎 3 ofertas para ti · 09/12 07:00

1. Back-end Developer (Python/Django) · 68/100
🏷 HedgeApple · getonbrd
🌎 Remoto · 📍 Remote
💰 3,000 - 5,000 USD/mes
🗣 Idiomas: EN B2
✅ Tienes: PostgreSQL, Git, Python, REST
📌 Te falta / resaltar: Django
Ver oferta
```

## La forma más fácil: en tu computadora, con un PDF

Si no quieres tocar GitHub, tokens ni correos, esta es la opción. Todo corre en tu compu y cada cierto
tiempo te deja un PDF en la carpeta que tú elijas, con las ofertas nuevas ordenadas para ti.

**Windows**

1. Arriba en esta página: botón verde **Code** → **Download ZIP**. Descomprímelo donde quieras.
2. Abre la carpeta y haz doble clic en **`instalar.bat`**. Si no tienes Python, lo instala solo (una vez).
3. Se abre una ventana con unas preguntas. Al final eliges si quieres buscar ya mismo.

**Mac o Linux**

```bash
git clone https://github.com/kev3322/job-radar.git
cd job-radar
bash instalar.sh            # o: bash instalar.sh --terminal  (si prefieres responder en la terminal)
```

En la ventana (o en la terminal, si te gusta más) te pregunta:

- tu **CV** (PDF, Word, imagen o texto). Lo lee para adivinar tu área y tus habilidades, y se queda en tu compu.
- qué **puestos** buscas, tu nivel y qué idiomas hablas.
- qué **modalidades** aceptas (remoto, híbrido, presencial), en orden de preferencia.
- un **sueldo mínimo** en USD al mes. Es el único filtro de sueldo.
- tus **prioridades**: países o regiones en orden (por ejemplo Estados Unidos, Canadá, LATAM), el idioma en el
  que prefieres trabajar y si quieres que suban las que pagan en dólares. Ojo: las prioridades **ordenan**, no
  esconden nada. Una oferta de un país que no pusiste igual aparece, solo que más abajo.
- la **carpeta** donde guardar los PDF y **cuándo** buscar: cada X horas o a horas fijas (por ejemplo 08:00 y 18:00).
- si quieres una **notificación** cuando hay un PDF nuevo (se puede apagar).

Cada PDF trae un resumen y una ficha por oferta: título y botón de postular **clickeables**, match con tu perfil,
% de tu CV, prioridad, sueldo convertido a USD, idiomas que piden, lo que tienes y lo que te falta.

Si tu compu estaba apagada a la hora programada, busca apenas la prendas. Para cambiar algo vuelve a abrir
`instalar.bat` (o `bash instalar.sh`). Para quitar la búsqueda automática: `.venv\Scripts\python -m job_radar unschedule`
(en Mac/Linux `.venv/bin/python -m job_radar unschedule`).

¿Quieres mejorar tu CV antes? En la primera pantalla hay un botón **career-ops** que te explica qué es, cuántas
estrellas tiene en GitHub y cómo instalarlo con tres comandos. Es opcional.

## Para cualquier carrera, no solo programadores

job-radar no asume que programas. Tú le dices **tu rubro** y **los puestos que buscas**, con tus palabras:

- `profile.yaml` → `fields: [health]` (o `sales_marketing`, `customer_service`, `finance_accounting`, `admin_hr`,
  `education`, `logistics_operations`, `hospitality_retail`, `engineering_construction`, `design_creative`, `legal`,
  `tech`; puedes elegir varios) y `target_roles: ["enfermera", "técnica en enfermería"]`.
- **Cada búsqueda usa tus puestos objetivo** (o `search_terms` en config.yaml). No se busca nada por defecto.
- Cada rubro trae su vocabulario de habilidades en español, inglés y portugués ("atención al paciente",
  "signos vitales", "conciliaciones bancarias", "CRM"…), así el puntaje y el % de CV funcionan para ese rubro.
- Los portales que casi solo publican empleos de tecnología (Get on Board, Remote OK, We Work Remotely) se
  omiten si tu rubro no es tecnología; pon `enabled: true` en uno para mantenerlo. ¿Sin carrera universitaria?
  No importa: pon los trabajos y habilidades que sí tienes.

¿No quieres editar YAML? Usa el **asistente de configuración**. Hace unas preguntas (en español, inglés o
portugués), puede leer tu CV para sugerir tu rubro y habilidades, y escribe los dos archivos:

```bash
python -m job_radar init            # o: python -m job_radar init --lang es
```

## Qué hace

| Paso | Qué hace |
|---|---|
| **Recolecta (en paralelo)** | 11 fuentes, todas por APIs o feeds públicos (ver abajo). |
| **Normaliza** | Un solo modelo de oferta para todas las fuentes; quita duplicados entre portales. Países por código ISO o por nombre en inglés, español o portugués. |
| **Analiza** | Modalidad (remoto / híbrido / presencial), **idiomas requeridos con nivel MCER** (inglés, portugués, francés, alemán, italiano, chino, japonés, español; "deseable" no cuenta) y sueldo mensual en USD con tus tipos de cambio. |
| **Puntúa (0–100)** | 70 % cobertura de las habilidades que pide la oferta (ponderada por tu nivel), 30 % coincidencia entre el título y los roles que buscas. Puede leer tus skills directamente de tu CV (`cv_file`). |
| **Filtra** | Modalidad, dónde puedes trabajar presencial, qué remotos te aceptan, sueldo mínimo, tus idiomas, antigüedad, palabras en el título, empresas y puntaje mínimo. Todo opcional. |
| **Notifica** | Telegram (una tarjeta por oferta con botón **Postular**), correo (tabla resumen y una tarjeta por oferta con botones **Postular** y **Adaptar CV**), Discord, Slack o un webhook JSON (n8n, Make, Zapier). Los sueldos se muestran convertidos a USD con **tipo de cambio en vivo**. Nunca repite una oferta ya enviada. |
| **Adapta tu CV** | En cada oferta: las palabras clave que pide el empleador, ordenadas; tu **match ATS**; qué agregar (skills que tienes pero tu CV no menciona) y qué no debes poner; un borrador adaptado que solo reordena y resalta tus propias líneas; y reescritura opcional con Claude (método XYZ / CAR, sin inventar experiencia). En el dashboard (privado, en tu navegador) y en la terminal. |
| **Seguimiento** | Dashboard web: ofertas por prioridad, estado de cada postulación (nueva → guardada → postulé → entrevista → oferta), notas, exportar/importar. |

### Fuentes

| Fuente | Cobertura | Filtros propios |
|---|---|---|
| [freehire.me](https://freehire.me) | Millones de ofertas de páginas de empleo de empresas, en todo el mundo | países, regiones, modalidad, seniority, antigüedad |
| [Workable](https://jobs.workable.com) | Todas las empresas que contratan con Workable | ubicación |
| [Get on Board](https://www.getonbrd.com) | Empleos tech en Latinoamérica | — |
| [Himalayas](https://himalayas.app) | Remoto | país del candidato |
| [Jobgether](https://jobgether.com) | Remoto | ubicación |
| [Jobicy](https://jobicy.com) | Remoto | región (latam, europe, usa…) |
| [Remote OK](https://remoteok.com) | Remoto | etiqueta |
| [We Work Remotely](https://weworkremotely.com) | Remoto | categoría |
| [Remotive](https://remotive.com) | Remoto | — |
| Páginas Greenhouse / Ashby / Lever / Workable | Empresas específicas, más una lista lista para usar de ~90 empresas tech/IA tomada de [career-ops](https://github.com/career-ops-hq/career-ops) (`lists: [career-ops]`) | palabras en el título |
| [JobSpy](https://github.com/speedyapply/JobSpy) (opcional) | LinkedIn, Indeed, Glassdoor, Google Jobs | ubicación, remoto |

## Flujo recomendado: primero career-ops, luego job-radar

job-radar está hecho para trabajar **junto a** [career-ops](https://github.com/career-ops-hq/career-ops)
(MIT, de [@santifer](https://github.com/santifer) y su comunidad), no para reemplazarlo. Cada uno hace lo que mejor sabe:

| Paso | Herramienta | Qué haces |
|---|---|---|
| 1. Mejorar tu CV base, una vez | **career-ops** (en tu computadora, dentro de Claude Code u otro CLI de IA) | `npx @santifer/career-ops init`, dale tu CV (PDF, Word…) y deja que arme y mejore `cv.md`. |
| 2. Darle ese CV a job-radar | job-radar | Copia `cv.md` a tu copia privada de job-radar y pon `cv_file: cv.md` en `profile.yaml`. Actualízalo cuando cambie tu CV (`.md`, `.pdf` o `.docx`). |
| 3. Recibir ofertas nuevas cada pocas horas | job-radar (GitHub Actions) | Cada oferta llega con su puntaje, el **% de sus palabras clave que menciona tu CV** y qué agregar. |
| 4. Adaptar y postular a las que te gustan | dashboard de job-radar, o career-ops para una evaluación a fondo y el PDF | `job-radar tailor --top 5 --career-ops <carpeta de career-ops>` las manda a career-ops. Tú lees, decides y presionas Enviar. |
| 5. ¿Te contrataron? | job-radar | Pon `JOB_RADAR_ENABLED` en `false`, o `paused: true` / `pause_until: 2027-03-01` en `config.yaml`. |

**Dos porcentajes distintos:** el **puntaje (0-100)** compara la oferta con las skills y roles de tu
`profile.yaml`. El **% de tu CV** (ATS) es la parte de las palabras clave de la oferta que tu CV realmente
menciona. Puntaje alto con % de CV bajo significa "encajas, pero tu CV todavía no lo dice": adáptalo.

## Inicio rápido (GitHub Actions, sin instalar nada)

1. Haz clic en **Use this template → Create a new repository** y elige **Private**. No hagas fork: un fork
   de un repositorio público siempre es público, y el bot guarda en tu copia las ofertas que encuentra (y tu perfil).
2. Ejecuta `python -m job_radar init` en tu computadora (ver [Para cualquier carrera](#para-cualquier-carrera-no-solo-programadores)) o edita
   **`profile.yaml`** (tu rubro, skills reales, idiomas y puestos que buscas) y **`config.yaml`** (fuentes,
   filtros, canales). En [`examples/`](examples/) hay configuraciones completas para distintas carreras y países: enfermería (Argentina), contabilidad (Chile), atención al cliente (México), backend/QA/seguridad (Colombia), datos (Brasil), frontend (España).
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

## Adapta tu CV a cada oferta

**En el dashboard:** entra a **Mi CV** y arrastra tu CV: **PDF, Word (.docx), imagen (PNG/JPG/WebP, leída
con OCR), .txt, .md o .tex**, o pégalo. El archivo se lee dentro de tu navegador y nunca se sube: el tipo
se comprueba por sus primeros bytes, el límite es 10 MB, los lectores (pdf.js, mammoth, tesseract.js) son
copias fijas servidas desde el mismo sitio, y una Content-Security-Policy estricta bloquea cualquier otro
dominio. Luego cada oferta muestra tu match ATS, y **Adaptar CV** abre el reporte, un borrador para copiar
o descargar, y un prompt listo para Claude (o career-ops) que reescribe tus logros con el método XYZ sin
inventar nada.

**En la terminal:**

```bash
# --cv acepta .md, .txt, .tex, .docx o .pdf (PDF necesita: pip install pypdf)
# Adapta tu CV para las 5 mejores ofertas de ahora (los borradores van a out/tailored/, que git ignora)
python -m job_radar tailor --cv cv.md --profile profile.yaml --config config.yaml --top 5

# Para una oferta que guardaste como texto
python -m job_radar tailor --cv cv.md --posting oferta.txt --title "QA Engineer" --company Acme --url https://...

# Opcional: que Claude reescriba cada borrador (pip install anthropic; ant auth login o ANTHROPIC_API_KEY)
python -m job_radar tailor --cv cv.md --top 5 --llm

# Opcional: también enviar las ofertas a career-ops (se agregan a <carpeta>/data/pipeline.md)
python -m job_radar tailor --cv cv.md --top 5 --career-ops ../career-ops
```

Cada oferta genera `NN-empresa-titulo.md` (el borrador) y `NN-empresa-titulo.report.json` (puntaje,
palabras clave, en tu CV / agregar / brechas, consejos). Mira [docs/CV.md](docs/CV.md) para los métodos
XYZ, CAR y STAR.

## n8n

[`n8n/`](n8n/) tiene dos flujos para importar: un **receptor** (el bot envía las ofertas a un webhook y n8n
las reparte a Telegram, Gmail, WhatsApp, Sheets…) y una **versión 100 % n8n** sin Python.

## Agregar la página de empleo de una empresa

| Si la URL es… | Agrega en `config.yaml` → `company_boards.boards` |
|---|---|
| `job-boards.greenhouse.io/EMPRESA` o tiene `?gh_jid=` | `{provider: greenhouse, name: EMPRESA}` |
| `jobs.lever.co/EMPRESA` | `{provider: lever, name: EMPRESA}` |
| `apply.workable.com/EMPRESA` | `{provider: workable, name: EMPRESA}` |

## Estructura del proyecto

```
src/job_radar/
  sources/      freehire · workable_search · getonbrd · himalayas · jobgether · jobicy
                remoteok · weworkremotely · remotive · ats (Greenhouse/Ashby/Lever/Workable) · jobspy_source
  classify.py   modalidad e idiomas con nivel MCER
  geo.py        códigos ISO de países <-> nombres (en/es/pt)
  scoring.py    perfil, puntaje 0-100, skills que tienes y que te faltan
  filters.py    las reglas de config.yaml
  tailor.py     palabras clave, match ATS, CV adaptado, reescritura con Claude
  pipeline.py   recolectar en paralelo → quitar duplicados → analizar → filtrar → ordenar
  digest.py     formato e idioma del resumen (en/es/pt)
  dashboard.py  datos para el dashboard web
  notify/       telegram · email · webhooks (discord, slack, n8n)
web/            dashboard estático (Vercel)
n8n/            flujos para importar
examples/       configuraciones por país y perfil
docs/           guía de CV: fórmula XYZ, STAR, ATS
```

## Uso responsable

- Solo APIs y feeds públicos. Algunas piden que las cites y que no consultes muy seguido (Jobicy: máximo
  una vez por hora; Remote OK: enlazar de vuelta). Cada oferta conserva el link a su fuente y el horario
  por defecto es cada 6 horas.
- freehire es gratis para uso personal; mostrar sus datos en tu propio producto requiere un plan pago.
- **job-radar nunca postula por ti y nunca inicia sesión en ningún portal**: tú decides y tú postulas.

## Cómo lo hice

Empecé job-radar para encontrar trabajo con mi propio CV sin revisar mil páginas a mano, y después quise que
le sirva a cualquiera, sea de la carrera que sea. Para programarlo me apoyé en Claude Code (por eso varios
commits lo tienen como coautor): yo decidí qué construir y cómo tenía que funcionar, y revisé y probé cada
cambio. Si algo no anda o se te ocurre una mejora, abre un issue.

## Agradecimientos

job-radar es un proyecto original, no un fork. Se apoya en:

- [pdf.js](https://github.com/mozilla/pdf.js) (Apache-2.0), [mammoth.js](https://github.com/mwilliamson/mammoth.js) (BSD-2) y [tesseract.js](https://github.com/naptha/tesseract.js) (Apache-2.0), incluidos en `web/vendor/` para leer el CV en el navegador.
- [JobSpy](https://github.com/speedyapply/JobSpy) (MIT), dependencia opcional para LinkedIn, Indeed, Glassdoor y Google Jobs.
- Tipos de cambio de [ExchangeRate-API](https://www.exchangerate-api.com) (endpoint libre y gratuito).
- Las APIs públicas de freehire, Workable, Get on Board, Himalayas, Jobgether, Jobicy, Remote OK, We Work Remotely y Remotive.
- [career-ops](https://github.com/career-ops-hq/career-ops), cuya idea de puntuar ofertas contra tu CV inspiró el puntaje; para adaptar el CV es un gran complemento (ver [docs/CV.md](docs/CV.md)).
  La lista de empresas `src/job_radar/company_lists/career-ops.yaml` viene de su `portals.example.yml` (MIT, © Santiago Fernández de Valderrama).

## Hoja de ruta

- [x] Adaptar el CV a cada oferta (match ATS, borrador adaptado, reescritura opcional con Claude, envío a career-ops).
- [ ] Exportar el CV adaptado a PDF compatible con ATS.
- [ ] Sincronizar el progreso del dashboard entre dispositivos.
- [ ] Más fuentes con APIs públicas.

## Licencia

[MIT](LICENSE)
