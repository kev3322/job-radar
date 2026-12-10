# 🔎 job-radar

[English](README.md) · **Español**

**Ofertas de trabajo para ti, de cualquier carrera, en un PDF que llega solo a tu computadora.**

Le das tu CV y lo que buscas. Cada cierto tiempo job-radar revisa varias páginas de empleo, se queda con las
ofertas que te sirven y te deja un PDF en la carpeta que elijas: cada oferta con su link para postular, qué tanto
encajas, el % de palabras clave que tu CV ya tiene y lo que te falta. Sin correo, sin contraseñas, sin cuentas.

![El asistente de configuración](docs/img/asistente.png)

## Instalar

**Windows**

1. Arriba en esta página: botón verde **Code** → **Download ZIP**. Descomprímelo donde quieras.
2. Abre la carpeta y haz doble clic en **`instalar.bat`**. Si no tienes Python, lo instala solo (una vez).
3. Se abre el asistente en tu navegador. Respondes cinco pasos y listo.

**Mac o Linux**

```bash
git clone https://github.com/kev3322/job-radar.git
cd job-radar
bash instalar.sh            # o: bash instalar.sh --terminal  (si prefieres responder en la terminal)
```

El asistente corre solo en tu compu (no es una página de internet). Tiene modo nocturno y está en español
e inglés. Si te gusta más la terminal, `--terminal` hace las mismas preguntas ahí.

## Qué te pregunta

1. **Tu CV** (PDF, Word, imagen o texto). Lo lee para adivinar tu área y tus habilidades. Es opcional.
2. **Qué buscas**: los puestos con tus palabras (te sugiere nombres mientras escribes y te avisa si algo
   parece mal escrito, como "enfermeraa" o "auxiliarcontable"), tus habilidades, tu nivel y tus idiomas.
   El área es opcional: la adivina por tu CV y tus puestos.
3. **Preferencias**: países o regiones en orden (escribes "p" y te salen Panamá, Paraguay, Perú…),
   modalidad en orden (remoto, híbrido, presencial), dónde vives, un monto mínimo en USD al mes y si quieres
   que suban las que pagan en dólares.
4. **Entrega**: la carpeta de los PDF, cuándo buscar (cada X horas o a horas fijas, como 08:00 y 18:00)
   y si quieres una notificación cuando hay un PDF nuevo.
5. **Listo**: guarda todo, programa la búsqueda y, si quieres, busca en ese momento.

**Prioridades no es lo mismo que filtros.** El monto mínimo y la modalidad filtran. Los países, el idioma y
los dólares solo **ordenan**: una oferta de un país que no elegiste igual aparece, más abajo.

## Qué trae cada PDF

![Ejemplo de PDF](docs/img/pdf-ejemplo.png)

- Una portada con tus filtros, tus prioridades y una tabla resumen. El título de cada oferta es un link.
- Una ficha por oferta: empresa, modalidad, lugar, sueldo convertido a USD, idiomas que pide, **Match**
  (qué tanto encaja con tu perfil, de 1 a 100), **CV** (% de las palabras clave de la oferta que tu CV menciona),
  lo que tienes, lo que te falta y el link para postular.
- Nunca te repite una oferta: guarda las que ya te mandó, aunque aparezcan otra vez en otra página.

Si tu compu estaba apagada a la hora programada, busca apenas la prendas.

## Para cualquier carrera

job-radar no asume que programas. Busca con los puestos que tú escribes, así que sirve para cualquier
carrera. Además trae vocabulario en español, inglés y portugués para 17 áreas, que ayuda a puntuar mejor:
tecnología, salud, psicología, ventas y marketing, atención al cliente, finanzas y contabilidad,
administración y RR. HH., educación, trabajo social, logística y transporte, hotelería y retail, ingeniería
civil y construcción, ingeniería industrial, agro y veterinaria, ciencias y laboratorio, diseño y legal. Si
lo tuyo no está, eliges "Otra" y funciona igual con tus puestos.

El área no decide si trabajas remoto o presencial: eso lo eliges aparte. Una enfermera puede pedir remoto y
le llegan las remotas que existan (teleenfermería, auditoría médica), o presencial y le llega lo de su ciudad.

Lo probé con dos personas inventadas, buscando de verdad:

| Persona (ficticia) | Cómo lo configuró | Resultado |
|---|---|---|
| Diego, contador en Chile | modo terminal, remoto o híbrido, mínimo 1200 USD | **20 ofertas** (Analista Contable, Contador General…) de LinkedIn, Indeed y Jobgether |
| Valeria, enfermera en Argentina | asistente en el navegador, presencial primero | 0 ofertas desde un servidor de GitHub: Indeed bloquea esos servidores y las remotas de enfermería pedían inglés alto o eran solo para EE.UU. Desde una PC de casa Indeed suele responder |

Para trabajos presenciales fuera de tecnología, la fuente más útil es Indeed (vía JobSpy), así que funciona
mejor corriendo en tu propia compu, que es justo para lo que está pensado.

## Cambiar algo, pausar o quitarlo

- **Cambiar tus respuestas:** vuelve a abrir `instalar.bat` (o `bash instalar.sh`).
- **¿Te contrataron?** Pon `paused: true` en `config.yaml`, o `pause_until: 2027-03-01`.
- **Quitar la búsqueda automática:** `.venv\Scripts\python -m job_radar unschedule`
  (en Mac/Linux `.venv/bin/python -m job_radar unschedule`).
- Todo lo que eliges queda en `profile.yaml` y `config.yaml`, con comentarios, por si prefieres editarlo a mano.

## Mejora tu CV con career-ops (opcional)

[career-ops](https://github.com/career-ops-hq/career-ops) (MIT, de [@santifer](https://github.com/santifer))
es un asistente con IA que te ayuda a crear o mejorar tu CV conversando, evaluar ofertas y adaptar el CV a
cada una. En el primer paso del asistente hay un botón que te explica qué es y cómo instalarlo:

```bash
npx @santifer/career-ops init
cd career-ops
claude      # o la app de IA que uses en la terminal
```

Necesitas [Node.js](https://nodejs.org) y una app de IA en la terminal. Con tu CV mejorado, vuelves a abrir el
asistente de job-radar y lo eliges: tu % de CV en cada oferta sube porque tu CV ya dice lo que sabes hacer.

## Qué cambiar en tu CV para cada oferta

job-radar no te arma un CV nuevo: cada quien tiene su formato. Te dice qué cambiar. En el PDF de ofertas,
cada una trae qué **agregar** a tu CV (lo que sabes pero no escribiste) y qué **subir** (lo que ya está pero
la oferta pide primero). Para una oferta en detalle:

```bash
.venv/bin/python -m job_radar tailor --cv data/my_cv.pdf --top 5        # Windows: .venv\Scripts\python ...
```

Para las 5 mejores ofertas te deja en `out/cv-suggestions/` una lista para marcar: qué agregar (solo si es
verdad), qué mover más arriba y en qué línea de tu CV está hoy, qué no tienes (para que no lo inventes) y
qué poner en tu titular. Si quieres el CV ya armado en PDF, career-ops lo hace. Más en [docs/CV.md](docs/CV.md).

## De dónde saca las ofertas

Solo de APIs y feeds públicos: [freehire](https://freehire.me), [Workable](https://jobs.workable.com),
[Get on Board](https://www.getonbrd.com), [Himalayas](https://himalayas.app), [Jobgether](https://jobgether.com),
[Jobicy](https://jobicy.com), [Remote OK](https://remoteok.com), [We Work Remotely](https://weworkremotely.com),
[Remotive](https://remotive.com), páginas de empresas en Greenhouse, Ashby, Lever y Workable (incluye ~90 empresas
de la lista de career-ops) y, con [JobSpy](https://github.com/speedyapply/JobSpy), LinkedIn, Indeed, Glassdoor y
Google Jobs. Los portales que casi solo publican tecnología se saltan si tu área es otra.

## Para desarrolladores

```bash
pip install -e . -r requirements-dev.txt
python -m pytest -q
python -m job_radar --dry-run -v      # busca y muestra, no guarda nada
```

El código está en `src/job_radar/`: `sources/` (cada página de empleo), `pipeline.py` (recolectar, quitar
duplicados, analizar, filtrar, ordenar), `priorities.py`, `report_pdf.py`, `wizard.py` + `webapp.py` + `webui/`
(el asistente), `local.py` (horario en Windows, Mac y Linux). Hay ejemplos por carrera y país en [`examples/`](examples/).

## Uso responsable

- Solo APIs y feeds públicos. Algunas piden que las cites y que no consultes muy seguido (Jobicy: máximo
  una vez por hora; Remote OK: enlazar de vuelta). Cada oferta conserva el link a su fuente y el horario
  por defecto es cada 10 horas.
- freehire es gratis para uso personal; mostrar sus datos en tu propio producto requiere un plan pago.
- **job-radar nunca postula por ti y nunca inicia sesión en ningún portal**: tú decides y tú postulas.

## Cómo lo hice

Empecé job-radar para encontrar trabajo con mi propio CV sin revisar mil páginas a mano, y después quise que
le sirva a cualquiera, sea de la carrera que sea. Para programarlo me apoyé en Claude Code (por eso varios
commits lo tienen como coautor): yo decidí qué construir y cómo tenía que funcionar, y revisé y probé cada
cambio. Si algo no anda o se te ocurre una mejora, abre un issue.

## Agradecimientos

job-radar es un proyecto original, no un fork. Se apoya en:

- [JobSpy](https://github.com/speedyapply/JobSpy) (MIT), dependencia opcional para LinkedIn, Indeed, Glassdoor y Google Jobs.
- Tipos de cambio de [ExchangeRate-API](https://www.exchangerate-api.com) (endpoint libre y gratuito).
- Las APIs públicas de freehire, Workable, Get on Board, Himalayas, Jobgether, Jobicy, Remote OK, We Work Remotely y Remotive.
- [career-ops](https://github.com/career-ops-hq/career-ops), cuya idea de puntuar ofertas contra tu CV inspiró el puntaje; para adaptar el CV es un gran complemento (ver [docs/CV.md](docs/CV.md)).
  La lista de empresas `src/job_radar/company_lists/career-ops.yaml` viene de su `portals.example.yml` (MIT, © Santiago Fernández de Valderrama).

## Hoja de ruta

- [x] Sugerencias de CV por oferta (match ATS, qué agregar, qué subir, qué te falta, envío a career-ops).
- [x] Puestos con autocompletado y aviso de errores de escritura.
- [ ] Más fuentes con APIs públicas.

## Licencia

[MIT](LICENSE)
