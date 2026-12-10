/* job-radar setup assistant. Talks only to the local server that opened it (127.0.0.1). */
"use strict";

const TOKEN = new URLSearchParams(location.search).get("t") || "";
const $ = (sel, el = document) => el.querySelector(sel);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const norm = (s) => String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

const I = {
  es: {
    note: "Todo se guarda en tu computadora. Sin correo, sin contraseñas.",
    steps: [["Tu CV", "Opcional"], ["Tu puesto", "Qué buscas"], ["Preferencias", "Países, modalidad, sueldo"], ["Entrega", "Carpeta y horario"], ["Listo", "Guardar y buscar"]],
    stepOf: (n, t) => `Paso ${n} de ${t}`, back: "Atrás", next: "Siguiente", nextTo: (s) => `Siguiente: ${s.toLowerCase()}`,
    dark: "Modo nocturno", light: "Modo claro",
    cvH: "Empecemos por tu CV", cvLead: "Lo leo para adivinar tu área y tus habilidades. Se queda en tu computadora.",
    drop: "Arrastra tu CV aquí", dropOr: "PDF, Word, imagen o texto · hasta 10 MB", pick: "Elegir archivo", reading: "Leyendo tu CV…",
    cvOk: "Listo, leí", cvField: "Área", cvSkills: "Habilidades que encontré", change: "Cambiar", noCv: "Seguir sin CV",
    noCvNote: "Sin CV funciona igual, pero no verás el % de tu CV en cada oferta.",
    coH: "¿Quieres mejorar tu CV primero?", coP: "career-ops es un asistente con IA que te ayuda a crear o mejorar tu CV. Es opcional.", coBtn: "Ver career-ops",
    jobH: "¿Qué trabajo buscas?", jobLead: "Escribe los puestos con tus palabras. Te sugerimos nombres mientras escribes y te avisamos si algo parece mal escrito.",
    fieldsH: "Tu área", fieldsS: "opcional", fieldsHint: "La adivinamos por tu CV y tus puestos. Sirve para puntuar mejor; no limita la búsqueda.",
    didYou: (a, b) => `¿Quisiste decir «${b}»? Escribiste «${a}».`, useIt: "Usar la sugerencia", keepIt: "Dejarlo así", asTyped: "Usar tal cual", rolesH: "Puestos que buscas", rolesP: "Escribe un puesto y pulsa Enter",
    rolesEx: "Ejemplos", skillsH: "Tus habilidades", skillsP: "Escribe una habilidad y pulsa Enter",
    levelH: "Nivel", levels: ["Practicante / junior", "Junior / intermedio", "Intermedio / senior", "Senior / líder"],
    langsH: "Idiomas que hablas", addLang: "Agregar idioma", needRoles: "Agrega al menos un puesto.",
    langLevels: { native: "Nativo", C2: "C2 · Experto", C1: "C1 · Avanzado", B2: "B2 · Intermedio alto", B1: "B1 · Intermedio", A2: "A2 · Básico", A1: "A1 · Principiante" },
    prefH: "¿Qué ofertas van primero?", prefLead: "Las prioridades ordenan la lista. Nada se oculta: un país que no elijas igual aparece, más abajo.",
    placesH: "Países y regiones, en orden", addPlace: "Agregar país o región", placeP: "Escribe: p → Panamá, Paraguay, Perú…",
    noPlace: "No hay un país con ese nombre. Revisa cómo lo escribiste.", region: "Región", noPrio: "Sin prioridad de país: se ordena solo por qué tanto encajas.",
    regions: { "north america": "Norteamérica", latam: "LATAM", europe: "Europa", worldwide: "Todo el mundo" },
    modesH: "Modalidad", modesS: "el número es tu orden", modes: { remote: ["Remoto", "Desde tu casa"], hybrid: ["Híbrido", "Algunos días en oficina"], onsite: ["Presencial", "En tu ciudad"] },
    needMode: "Elige al menos una modalidad.",
    liveH: "Dónde vives", country: "País", countryP: "Escribe tu país", city: "Ciudad", cityHint: "Para trabajos híbridos o presenciales",
    salH: "Monto mínimo", salS: "único filtro de sueldo", salAny: "Cualquier sueldo", perMonth: "USD al mes",
    noSal: "Incluir ofertas que no publican sueldo", usd: "Subir primero las ofertas que pagan en dólares",
    workLangH: "Idioma en el que prefieres trabajar", addWorkLang: "Agregar idioma",
    delH: "¿Dónde y cuándo te dejo el PDF?", delLead: "Cada búsqueda crea un PDF con links que puedes abrir con un clic.",
    folderH: "Carpeta", choose: "Elegir…", folderHint: "Si la carpeta no existe, la creo.",
    whenH: "Cuándo buscar", every: "Cada cierto tiempo", at: "A horas fijas", everyL: "Cada", hours: "horas",
    addTime: "Agregar hora", needTime: "Agrega al menos una hora.",
    asleep: "Si tu compu estaba apagada a esa hora, busco apenas la prendas.",
    notifyH: "Avisos", notify: "Mostrar una notificación cuando haya un PDF nuevo",
    doneH: "Revisa y guarda", doneLead: "Puedes volver a cualquier paso desde la izquierda.",
    sumCv: "CV", sumRoles: "Puestos", sumModes: "Modalidad", sumPlaces: "Prioridad de países", sumSal: "Monto mínimo",
    sumFolder: "Carpeta", sumWhen: "Horario", sumNotify: "Avisos", yes: "Sí", no: "No", none: "Ninguno",
    everyTxt: (h) => `Cada ${h} horas`, atTxt: (t) => `A las ${t}`,
    save: "Guardar y programar", saving: "Guardando…", saved: "Guardado. Tu búsqueda quedó programada.",
    savedNoSched: "Guardado. No pude programar la búsqueda automática:", run: "Buscar ahora", running: "Buscando ofertas… puede tardar unos minutos.",
    runDone: "Listo. Abrí tu PDF.", runNone: "Esta vez no hubo ofertas nuevas que pasen tus filtros. Volveré a buscar según tu horario.",
    openFolder: "Abrir carpeta", finish: "Terminar", bye: "Puedes cerrar esta pestaña.",
    coStars: (n) => `${n} estrellas en GitHub`, coStarsNa: "Estrellas en GitHub: mira la página",
    coWhat: ["Crear o mejorar tu CV conversando, sin editar nada a mano", "Evaluar una oferta: qué tanto encajas y qué te falta", "Adaptar tu CV a cada oferta y exportarlo en PDF"],
    coNeeds: "Necesitas Node.js y una app de IA en la terminal, como Claude Code (de pago) o Codex.",
    coHow: "Cómo instalarlo (en una terminal, una línea a la vez):", copy: "Copiar", copied: "Copiado", close: "Cerrar", by: "por @santifer · licencia MIT",
    err: "Algo falló:",
  },
  en: {
    note: "Everything stays on your computer. No email, no passwords.",
    steps: [["Your CV", "Optional"], ["Your job", "What you look for"], ["Preferences", "Countries, mode, salary"], ["Delivery", "Folder and schedule"], ["Done", "Save and search"]],
    stepOf: (n, t) => `Step ${n} of ${t}`, back: "Back", next: "Next", nextTo: (s) => `Next: ${s.toLowerCase()}`,
    dark: "Dark mode", light: "Light mode",
    cvH: "Let's start with your CV", cvLead: "I read it to guess your field and skills. It stays on your computer.",
    drop: "Drop your CV here", dropOr: "PDF, Word, image or text · up to 10 MB", pick: "Choose file", reading: "Reading your CV…",
    cvOk: "Done, I read", cvField: "Field", cvSkills: "Skills I found", change: "Change", noCv: "Continue without a CV",
    noCvNote: "It works without a CV, but you won't see your CV % for each job.",
    coH: "Want to improve your CV first?", coP: "career-ops is an AI assistant that helps you create or improve your CV. Optional.", coBtn: "See career-ops",
    jobH: "What job are you looking for?", jobLead: "Write the job titles in your own words. We suggest names as you type and warn you if something looks misspelled.",
    fieldsH: "Your field", fieldsS: "optional", fieldsHint: "We guess it from your CV and job titles. It helps scoring; it does not limit the search.",
    didYou: (a, b) => `Did you mean “${b}”? You typed “${a}”.`, useIt: "Use the suggestion", keepIt: "Keep it", asTyped: "Use as typed", rolesH: "Job titles", rolesP: "Type a job title and press Enter",
    rolesEx: "Examples", skillsH: "Your skills", skillsP: "Type a skill and press Enter",
    levelH: "Level", levels: ["Intern / junior", "Junior / mid", "Mid / senior", "Senior / lead"],
    langsH: "Languages you speak", addLang: "Add language", needRoles: "Add at least one job title.",
    langLevels: { native: "Native", C2: "C2 · Proficient", C1: "C1 · Advanced", B2: "B2 · Upper intermediate", B1: "B1 · Intermediate", A2: "A2 · Elementary", A1: "A1 · Beginner" },
    prefH: "Which jobs go first?", prefLead: "Priorities sort the list. Nothing is hidden: a country you don't pick still shows up, lower down.",
    placesH: "Countries and regions, in order", addPlace: "Add a country or region", placeP: "Type: p → Panama, Paraguay, Peru…",
    noPlace: "No country with that name. Check the spelling.", region: "Region", noPrio: "No country priority: sorted only by how well you fit.",
    regions: { "north america": "North America", latam: "LATAM", europe: "Europe", worldwide: "Worldwide" },
    modesH: "Work mode", modesS: "the number is your order", modes: { remote: ["Remote", "From home"], hybrid: ["Hybrid", "Some days at the office"], onsite: ["On-site", "In your city"] },
    needMode: "Pick at least one work mode.",
    liveH: "Where you live", country: "Country", countryP: "Type your country", city: "City", cityHint: "For hybrid or on-site jobs",
    salH: "Minimum pay", salS: "the only salary filter", salAny: "Any salary", perMonth: "USD per month",
    noSal: "Include jobs that don't post a salary", usd: "Move jobs paid in US dollars up",
    workLangH: "Language you'd rather work in", addWorkLang: "Add language",
    delH: "Where and when should I leave the PDF?", delLead: "Each search makes a PDF with links you open with one click.",
    folderH: "Folder", choose: "Choose…", folderHint: "If the folder doesn't exist, I create it.",
    whenH: "When to search", every: "Every few hours", at: "At fixed times", everyL: "Every", hours: "hours",
    addTime: "Add a time", needTime: "Add at least one time.",
    asleep: "If your computer was off at that time, I search as soon as it's back on.",
    notifyH: "Notifications", notify: "Show a notification when a new PDF is ready",
    doneH: "Review and save", doneLead: "You can go back to any step from the left.",
    sumCv: "CV", sumRoles: "Job titles", sumModes: "Work mode", sumPlaces: "Country priority", sumSal: "Minimum pay",
    sumFolder: "Folder", sumWhen: "Schedule", sumNotify: "Notifications", yes: "Yes", no: "No", none: "None",
    everyTxt: (h) => `Every ${h} hours`, atTxt: (t) => `At ${t}`,
    save: "Save and schedule", saving: "Saving…", saved: "Saved. Your search is scheduled.",
    savedNoSched: "Saved. I couldn't schedule the automatic search:", run: "Search now", running: "Searching jobs… it can take a few minutes.",
    runDone: "Done. I opened your PDF.", runNone: "No new jobs passed your filters this time. I'll search again on your schedule.",
    openFolder: "Open folder", finish: "Finish", bye: "You can close this tab.",
    coStars: (n) => `${n} stars on GitHub`, coStarsNa: "GitHub stars: see the page",
    coWhat: ["Create or improve your CV by chatting, nothing to edit by hand", "Evaluate a job: how well you fit and what you lack", "Tailor your CV to each job and export it as PDF"],
    coNeeds: "You need Node.js and an AI app for the terminal, such as Claude Code (paid) or Codex.",
    coHow: "How to install it (in a terminal, one line at a time):", copy: "Copy", copied: "Copied", close: "Close", by: "by @santifer · MIT license",
    err: "Something failed:",
  },
};

const COMMON = ["us", "ca", "ar", "bo", "br", "cl", "co", "cr", "cu", "do", "ec", "gt", "hn", "mx", "ni", "pa", "pe", "pr", "py", "sv", "uy", "ve",
  "es", "pt", "gb", "ie", "de", "fr", "it", "nl", "ch", "au", "nz"];
const REGION_KEYS = ["north america", "latam", "europe", "worldwide"];
const LANG_CODES = ["es", "en", "pt", "fr", "de", "it", "zh", "ja"];
const TIMES = Array.from({ length: 48 }, (_, i) => `${String(Math.floor(i / 2)).padStart(2, "0")}:${i % 2 ? "30" : "00"}`);

let B = null; // boot data from the server
const S = {
  step: 0, lang: "es", theme: "light", cv: null, cvState: "", fields: [], fieldsTouched: false, roleFix: null, roles: [], skills: [], level: "2",
  languages: [["es", "native"]], country: "", city: "", modes: ["remote", "hybrid"], min_salary: 1500, include_without_salary: true,
  prio: ["us", "ca", "latam"], prio_languages: ["es"], usd: true, folder: "", folderTouched: false, schedMode: "every", every: 10,
  at: ["08:00", "18:00"], notify: true, result: null, run: null, error: "",
};
let T = I.es;

// ------------------------------------------------------------------ server
async function api(path, body, raw) {
  const opts = { method: "POST", headers: { "X-Token": TOKEN } };
  if (raw) { opts.body = raw.data; opts.headers["X-Filename"] = encodeURIComponent(raw.name).replace(/%20/g, " "); }
  else { opts.body = JSON.stringify(body || {}); opts.headers["Content-Type"] = "application/json"; }
  const r = await fetch(path, opts);
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || r.status);
  return j;
}

// ------------------------------------------------------------------ names
let regionNames = null;
function countryName(code, lang = S.lang) {
  if (REGION_KEYS.includes(code)) return T.regions[code];
  try { return new Intl.DisplayNames([lang], { type: "region" }).of(code.toUpperCase()); } catch (e) { return code.toUpperCase(); }
}
function langName(code) {
  try { const n = new Intl.DisplayNames([S.lang], { type: "language" }).of(code); return n.charAt(0).toUpperCase() + n.slice(1); } catch (e) { return code; }
}
function placeOptions(exclude) {
  const regions = REGION_KEYS.map((k) => ({ value: k, label: T.regions[k], tag: T.region }));
  const countries = (B ? B.countries : []).filter((c) => /^[a-z]{2}$/.test(c)).map((c) => ({ value: c, label: countryName(c), tag: "" }))
    .filter((o) => o.label && o.label.toLowerCase() !== o.value)
    .sort((a, b) => a.label.localeCompare(b.label, S.lang));
  const first = ["us", "ca"].map((c) => countries.find((o) => o.value === c)).filter(Boolean);
  // Countries people here look for most come first among the matches: "arg" -> Argentina before Argelia.
  const common = countries.filter((o) => COMMON.includes(o.value) && !["us", "ca"].includes(o.value));
  const rest = countries.filter((o) => !COMMON.includes(o.value));
  return first.concat(regions, common, rest).filter((o) => !exclude.includes(o.value));
}

// ---------------------------------------------------- combobox with type-ahead
function combo(host, { id, label, placeholder, options, onPick, empty, value }) {
  host.innerHTML = `<div class="combo">${label ? `<label class="l" for="${id}">${esc(label)}</label>` : ""}
    <div class="field"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true" style="color:var(--muted)"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
    <input id="${id}" type="text" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="${id}-pop" placeholder="${esc(placeholder)}" value="${esc(value || "")}">
    <button type="button" class="chev" tabindex="-1" aria-label="${esc(label || placeholder)}"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button></div>
    <div class="pop" id="${id}-pop" role="listbox" hidden></div></div>`;
  const input = $("input", host), pop = $(".pop", host);
  let list = [], hl = 0;
  const filter = () => {
    const q = norm(input.value.trim()), all = options();
    if (!q) return all;
    const starts = all.filter((o) => norm(o.label).startsWith(q));
    const words = all.filter((o) => !norm(o.label).startsWith(q) && norm(o.label).split(/[\s-]+/).some((w) => w.startsWith(q)));
    return starts.concat(words);
  };
  const draw = () => {
    list = filter(); hl = Math.min(hl, Math.max(0, list.length - 1));
    pop.hidden = false; input.setAttribute("aria-expanded", "true");
    pop.innerHTML = list.length ? list.map((o, i) => `<button type="button" role="option" class="opt${i === hl ? " hl" : ""}" data-i="${i}" id="${id}-o${i}" aria-selected="${i === hl}">
      <span>${esc(o.label)}</span><small>${esc(o.tag || "")}</small></button>`).join("") : `<div class="empty">${esc(empty)}</div>`;
    const cur = $(`#${id}-o${hl}`, pop); if (cur) { cur.scrollIntoView({ block: "nearest" }); input.setAttribute("aria-activedescendant", cur.id); }
  };
  const close = () => { pop.hidden = true; input.setAttribute("aria-expanded", "false"); };
  const pick = (o) => { if (!o) return; input.value = ""; hl = 0; close(); onPick(o); };
  input.addEventListener("input", () => { hl = 0; draw(); });
  input.addEventListener("focus", draw);
  input.addEventListener("blur", () => setTimeout(close, 120));
  input.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") { e.preventDefault(); hl = Math.min(hl + 1, list.length - 1); draw(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); hl = Math.max(hl - 1, 0); draw(); }
    else if (e.key === "Enter") { e.preventDefault(); if (!pop.hidden) pick(list[hl]); }
    else if (e.key === "Escape") close();
  });
  pop.addEventListener("mousedown", (e) => { const b = e.target.closest(".opt"); if (b) { e.preventDefault(); pick(list[+b.dataset.i]); } });
  $(".chev", host).addEventListener("mousedown", (e) => { e.preventDefault(); if (pop.hidden) { input.focus(); draw(); } else close(); });
  return input;
}

// ----------------------------------------------------------------- pieces
const ICON = {
  up: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m18 15-6-6-6 6"/></svg>',
  down: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>',
  x: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>',
  check: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>',
  moon: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>',
  sun: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
  file: '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true" style="color:var(--accent)"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/></svg>',
};
function orderedList(arr, label, key) {
  return `<ol class="olist">${arr.map((v, i) => `<li><span class="num">${i + 1}</span><span class="name">${esc(label(v))}</span>
    <button type="button" class="mini" data-act="up" data-k="${key}" data-i="${i}" aria-label="▲">${ICON.up}</button>
    <button type="button" class="mini" data-act="down" data-k="${key}" data-i="${i}" aria-label="▼">${ICON.down}</button>
    <button type="button" class="mini" data-act="rm" data-k="${key}" data-i="${i}" aria-label="✕">${ICON.x}</button></li>`).join("")}</ol>`;
}
function tagInput(key, placeholder) {
  return `<div class="tags" id="tags-${key}">${S[key].map((v, i) => `<span class="tag">${esc(v)}<button type="button" data-act="rm" data-k="${key}" data-i="${i}" aria-label="✕">×</button></span>`).join("")}</div>
    <div class="field"><input type="text" id="in-${key}" data-tags="${key}" placeholder="${esc(placeholder)}" autocomplete="off"></div>`;
}
const sw = (key, text) => `<button type="button" class="switch" role="switch" aria-checked="${!!S[key]}" data-switch="${key}"><span class="track"></span><span>${esc(text)}</span></button>`;

// ------------------------------------------- job titles: autocomplete + "did you mean ...?"
// Same logic as roles.py (suggest / fields_for_roles); keep them in sync.
let CAT = null;
function cat() {
  if (CAT) return CAT;
  const titles = [], byNorm = new Map(), words = new Map();
  Object.values(B.titles).flat().forEach((t) => { const k = norm(t); if (!byNorm.has(k)) { byNorm.set(k, t); titles.push(t); } });
  titles.forEach((t) => t.split(/\s+/).forEach((w) => { const k = norm(w); if (!words.has(k)) words.set(k, w === w.toUpperCase() ? w : w.toLowerCase()); }));
  B.extraWords.forEach((w) => { const k = norm(w); if (!words.has(k)) words.set(k, w); });
  const squashed = new Map([...byNorm].map(([k, t]) => [k.replace(/ /g, ""), t]));
  return (CAT = { titles, byNorm, squashed, words });
}
function distance(a, b) { // edit distance; swapping two neighbour letters counts as one typo
  const d = Array.from({ length: a.length + 1 }, (_, i) => Array.from({ length: b.length + 1 }, (_, j) => (i * j === 0 ? i + j : 0)));
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) {
    d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] !== b[j - 1] ? 1 : 0));
    if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1);
  }
  return d[a.length][b.length];
}
function closeWord(w, words) {
  const limit = w.length < 7 ? 1 : 2; let best = null, bd = limit + 1;
  for (const k of words.keys()) {
    if (k[0] !== w[0] || Math.abs(k.length - w.length) > limit) continue;
    const dd = distance(w, k); if (dd < bd) { best = k; bd = dd; }
  }
  return best;
}
function splitWord(w, words) {
  for (let i = 3; i < w.length - 2; i++) if (words.has(w.slice(0, i)) && words.has(w.slice(i))) return `${w.slice(0, i)} ${w.slice(i)}`;
  return null;
}
function suggestRole(title) {
  const n = norm(title.trim()); if (!n) return null;
  const { byNorm, squashed, words } = cat();
  if (byNorm.has(n)) return null;
  const keepCase = (fix) => (/^[A-ZÁÉÍÓÚÑ]/.test(title.trim()) ? fix[0].toUpperCase() + fix.slice(1) : fix);
  if (squashed.has(n.replace(/ /g, ""))) return keepCase(squashed.get(n.replace(/ /g, "")));
  let raw = title.trim().split(/\s+/); const parts = n.split(/\s+/); if (raw.length !== parts.length) raw = parts;
  let changed = false;
  const fixed = parts.map((w, i) => {
    if (words.has(w) || w.length < 4 || /^\d+$/.test(w)) return raw[i];
    const alt = splitWord(w, words) || closeWord(w, words);
    if (!alt) return raw[i];
    changed = true; return alt.split(" ").map((p) => words.get(p) || p).join(" ");
  });
  if (!changed) return null;
  const guess = fixed.join(" ");
  return keepCase(byNorm.get(norm(guess)) || guess);
}
function fieldsForRoles(roles) {
  const hits = {};
  roles.forEach((r) => { const n = norm(r);
    Object.entries(B.titles).forEach(([f, ts]) => { if (ts.some((t) => { const k = norm(t); return k === n || n.includes(k) || (n.length >= 5 && k.includes(n)); })) hits[f] = (hits[f] || 0) + 1; }); });
  return Object.keys(hits).sort((a, b) => hits[b] - hits[a]);
}
function autoFields() {
  if (S.fieldsTouched) return;
  S.fields = Array.from(new Set((S.cv ? S.cv.fields : []).concat(fieldsForRoles(S.roles)))).slice(0, 3);
}
function addRole(v, quiet) {
  v = v.trim().replace(/,$/, "").trim(); if (!v || S.roles.some((x) => norm(x) === norm(v))) return;
  S.roles.push(v.slice(0, 80));
  const fix = suggestRole(v);
  S.roleFix = fix && norm(fix) !== norm(v) && !S.roles.some((x) => norm(x) === norm(fix)) ? { from: v, to: fix } : null;
  autoFields();
  if (!quiet) { render(); const again = $("#in-roles"); if (again) again.focus(); }
}
function roleInput() {
  const fx = S.roleFix && S.roles.includes(S.roleFix.from) ? S.roleFix : null;
  return `<div class="tags" id="tags-roles">${S.roles.map((v, i) => `<span class="tag">${esc(v)}<button type="button" data-act="rm" data-k="roles" data-i="${i}" aria-label="✕">×</button></span>`).join("")}</div>
    <div class="combo"><div class="field"><input type="text" id="in-roles" role="combobox" aria-expanded="false" aria-controls="roles-pop" placeholder="${esc(T.rolesP)}" autocomplete="off"></div>
    <div class="pop" id="roles-pop" role="listbox" hidden></div></div>
    ${fx ? `<div class="fix" role="status"><span>${esc(T.didYou(fx.from, fx.to))}</span>
      <span class="row-btns"><button type="button" class="btn primary" data-fix="use">${esc(T.useIt)}: ${esc(fx.to)}</button><button type="button" class="btn" data-fix="keep">${esc(T.keepIt)}</button></span></div>` : ""}`;
}
function wireRoles() {
  const input = $("#in-roles"), pop = $("#roles-pop"); if (!input) return;
  let list = [], hl = 0;
  const filter = () => {
    const raw = input.value.trim(), q = norm(raw); if (q.length < 2) return [];
    const mine = S.fields.flatMap((f) => B.titles[f] || []);
    const all = Array.from(new Set(mine.concat(cat().titles))).filter((t) => !S.roles.some((x) => norm(x) === norm(t)));
    const starts = all.filter((t) => norm(t).startsWith(q));
    const words = all.filter((t) => !norm(t).startsWith(q) && norm(t).split(/[\s/-]+/).some((w) => w.startsWith(q)));
    const out = starts.concat(words).slice(0, 8).map((t) => ({ value: t, label: t, tag: "" }));
    if (!out.some((o) => norm(o.value) === q)) out.push({ value: raw, label: raw, tag: T.asTyped });
    return out;
  };
  const close = () => { pop.hidden = true; input.setAttribute("aria-expanded", "false"); };
  const draw = () => {
    list = filter(); hl = Math.min(hl, Math.max(0, list.length - 1));
    if (!list.length) return close();
    pop.hidden = false; input.setAttribute("aria-expanded", "true");
    pop.innerHTML = list.map((o, i) => `<button type="button" role="option" class="opt${i === hl ? " hl" : ""}" data-i="${i}" id="roles-o${i}" aria-selected="${i === hl}"><span>${esc(o.label)}</span><small>${esc(o.tag)}</small></button>`).join("");
    const cur = $(`#roles-o${hl}`, pop); if (cur) { cur.scrollIntoView({ block: "nearest" }); input.setAttribute("aria-activedescendant", cur.id); }
  };
  input.addEventListener("input", () => { hl = 0; draw(); });
  input.addEventListener("blur", () => setTimeout(close, 120));
  input.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") { e.preventDefault(); hl = Math.min(hl + 1, list.length - 1); draw(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); hl = Math.max(hl - 1, 0); draw(); }
    else if (e.key === "Enter" || e.key === ",") { e.preventDefault(); const typed = input.value, o = e.key === "Enter" && !pop.hidden && list[hl]; input.value = ""; addRole(o ? o.value : typed); }
    else if (e.key === "Escape") close();
  });
  pop.addEventListener("mousedown", (e) => { const b = e.target.closest(".opt"); if (b) { e.preventDefault(); input.value = ""; addRole(list[+b.dataset.i].value); } });
}

// ------------------------------------------------------------------ steps
const STEPS = [
  { draw: stepCv, sub: () => (S.cv ? S.cv.name : I[S.lang].steps[0][1]) },
  { draw: stepJob, sub: () => S.roles.join(", ") || I[S.lang].steps[1][1], valid: () => (S.roles.length ? "" : T.needRoles) },
  { draw: stepPrefs, sub: () => S.prio.map((p) => countryName(p)).join(", ") || I[S.lang].steps[2][1], valid: () => (S.modes.length ? "" : T.needMode) },
  { draw: stepDelivery, sub: () => (S.schedMode === "at" ? S.at.join(", ") : T.everyTxt(S.every)), valid: () => (S.schedMode === "at" && !S.at.length ? T.needTime : "") },
  { draw: stepDone, sub: () => I[S.lang].steps[4][1] },
];

function stepCv(c) {
  c.innerHTML = head(T.cvH, T.cvLead) + `<div class="grid"><div class="col">
    <div class="drop" id="drop">${ICON.file}<strong>${esc(T.drop)}</strong><span class="hint">${esc(T.dropOr)}</span>
      <div class="row-btns"><label class="btn primary" for="cvfile">${esc(T.pick)}</label><input type="file" id="cvfile" hidden accept=".pdf,.docx,.txt,.md,.tex,.png,.jpg,.jpeg"></div>
      <div id="cvstate" aria-live="polite"></div></div>
    ${S.cv ? "" : `<p class="hint">${esc(T.noCvNote)}</p>`}</div>
    <div class="col"><section class="card"><h2>${esc(T.coH)}</h2><p class="hint">${esc(T.coP)}</p><div><button type="button" class="btn" id="co">${esc(T.coBtn)}</button></div></section></div></div>`;
  drawCvState();
  const drop = $("#drop"), file = $("#cvfile");
  file.addEventListener("change", () => file.files[0] && sendCv(file.files[0]));
  ["dragenter", "dragover"].forEach((e) => drop.addEventListener(e, (ev) => { ev.preventDefault(); drop.classList.add("over"); }));
  ["dragleave", "drop"].forEach((e) => drop.addEventListener(e, (ev) => { ev.preventDefault(); drop.classList.remove("over"); }));
  drop.addEventListener("drop", (ev) => ev.dataTransfer.files[0] && sendCv(ev.dataTransfer.files[0]));
  $("#co").addEventListener("click", careerOps);
}
function drawCvState() {
  const el = $("#cvstate"); if (!el) return;
  if (S.cvState === "reading") el.innerHTML = `<span class="row-btns" style="align-items:center"><span class="spin"></span>${esc(T.reading)}</span>`;
  else if (S.cvState && S.cvState !== "ok") el.innerHTML = `<p class="err">${esc(S.cvState)}</p>`;
  else if (S.cv) el.innerHTML = `<p class="ok" style="margin:0">${ICON.check} ${esc(T.cvOk)} <strong>${esc(S.cv.name)}</strong></p>
    <p class="hint">${esc(T.cvField)}: ${esc(S.cv.fields.map(fieldLabel).join(", ") || "-")} · ${esc(T.cvSkills)}: ${esc(S.cv.skills.slice(0, 12).join(", ") || "-")}</p>`;
  else el.innerHTML = "";
}
async function sendCv(f) {
  if (f.size > 10 * 1024 * 1024) { S.cvState = "10 MB"; return drawCvState(); }
  S.cvState = "reading"; drawCvState();
  try {
    const r = await api("/api/cv", null, { data: f, name: f.name });
    S.cv = r; S.cvState = "ok";
    if (r.fields.length && !S.fieldsTouched) S.fields = Array.from(new Set(r.fields.concat(fieldsForRoles(S.roles)))).slice(0, 3);
    S.skills = Array.from(new Set(S.skills.concat(r.skills)));
  } catch (e) { S.cvState = `${T.err} ${e.message}`; }
  render();
}
const fieldLabel = (id) => { const f = B.fields.find((x) => x.id === id); return f ? f.label[S.lang] || f.label.en : id; };

function stepJob(c) {
  const ex = S.fields.flatMap((f) => ((B.fields.find((x) => x.id === f) || {}).examples || {})[S.lang === "es" ? "es" : "en"] || []).filter((r) => !S.roles.some((x) => norm(x) === norm(r))).slice(0, 4);
  c.innerHTML = head(T.jobH, T.jobLead) + `<div class="grid"><div class="col">
    <section class="card"><h2>${esc(T.fieldsH)} <small>· ${esc(T.fieldsS)}</small></h2><p class="hint" style="margin-top:0">${esc(T.fieldsHint)}</p>
      <div class="chips">${B.fields.map((f) => `<button type="button" class="chip" data-field="${f.id}" aria-pressed="${S.fields.includes(f.id)}">${esc(f.label[S.lang] || f.label.en)}</button>`).join("")}</div></section>
    <section class="card"><h2><label for="lvl">${esc(T.levelH)}</label></h2>
      <select class="sel" id="lvl">${T.levels.map((l, i) => `<option value="${i + 1}"${S.level === String(i + 1) ? " selected" : ""}>${esc(l)}</option>`).join("")}</select></section></div>
    <div class="col"><section class="card"><h2><label for="in-roles">${esc(T.rolesH)}</label></h2>${roleInput()}
      ${ex.length ? `<p class="hint">${esc(T.rolesEx)}: ${ex.map((r) => `<button type="button" class="chip" data-addrole="${esc(r)}" style="height:30px;font-size:13px">+ ${esc(r)}</button>`).join(" ")}</p>` : ""}</section>
    <section class="card"><h2><label for="in-skills">${esc(T.skillsH)}</label></h2>${tagInput("skills", T.skillsP)}</section>
    <section class="card"><h2>${esc(T.langsH)}</h2>
      <div class="col" style="gap:8px">${S.languages.map(([code, lvl], i) => `<div style="display:flex;gap:8px;align-items:center">
        <span style="flex:1">${esc(langName(code))}</span>
        <select class="sel" style="width:220px" data-langlvl="${i}" aria-label="${esc(langName(code))}">${Object.entries(T.langLevels).map(([k, v]) => `<option value="${k}"${k === lvl ? " selected" : ""}>${esc(v)}</option>`).join("")}</select>
        <button type="button" class="mini" data-act="rm" data-k="languages" data-i="${i}" aria-label="✕">${ICON.x}</button></div>`).join("")}</div>
      <div id="addlang"></div></section></div></div>`;
  combo($("#addlang"), { id: "addlang-in", placeholder: T.addLang, empty: T.noPlace,
    options: () => LANG_CODES.concat(["nl", "ko", "ru", "ar", "pl", "sv", "qu"]).filter((c) => !S.languages.some(([x]) => x === c)).map((c) => ({ value: c, label: langName(c) })),
    onPick: (o) => { S.languages.push([o.value, "B1"]); render(); } });
  wireRoles();
  $("#lvl").addEventListener("change", (e) => (S.level = e.target.value));
}

function stepPrefs(c) {
  c.innerHTML = head(T.prefH, T.prefLead) + `<div class="grid"><div class="col">
    <section class="card"><h2>${esc(T.placesH)}</h2><div id="places"></div>
      ${S.prio.length ? orderedList(S.prio, (v) => countryName(v), "prio") : `<p class="hint">${esc(T.noPrio)}</p>`}</section>
    <section class="card"><h2>${esc(T.workLangH)}</h2><div id="worklang"></div>${orderedList(S.prio_languages, langName, "prio_languages")}</section></div>
    <div class="col"><section class="card"><h2>${esc(T.modesH)} <small>· ${esc(T.modesS)}</small></h2>
      <div class="modes">${["remote", "hybrid", "onsite"].map((m) => { const k = S.modes.indexOf(m); return `<button type="button" class="mode" data-mode="${m}" aria-pressed="${k >= 0}">
        <span class="row"><span>${esc(T.modes[m][0])}</span><span class="badge">${k >= 0 ? k + 1 : ""}</span></span><span class="d">${esc(T.modes[m][1])}</span></button>`; }).join("")}</div></section>
    <section class="card"><h2>${esc(T.liveH)}</h2><div id="country"></div>
      ${S.modes.some((m) => m !== "remote") ? `<div><label class="l" for="city">${esc(T.city)}</label><div class="field"><input id="city" type="text" value="${esc(S.city)}" placeholder="${esc(T.cityHint)}"></div></div>` : ""}</section>
    <section class="card"><h2><label for="monto">${esc(T.salH)}</label> <small>· ${esc(T.salS)}</small></h2>
      <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap"><div class="stepper"><button type="button" data-sal="-100" aria-label="-100">−</button>
        <span class="hint" style="padding-left:4px">US$</span><input id="monto" type="text" inputmode="numeric" value="${S.min_salary}" aria-describedby="saltxt">
        <button type="button" data-sal="100" aria-label="+100">+</button></div><span class="hint" id="saltxt">${esc(salText())}</span></div>
      <input type="range" id="salr" min="0" max="8000" step="100" value="${Math.min(S.min_salary, 8000)}" aria-label="${esc(T.salH)}">
      ${sw("include_without_salary", T.noSal)}${sw("usd", T.usd)}</section></div></div>`;
  combo($("#places"), { id: "place-in", label: T.addPlace, placeholder: T.placeP, empty: T.noPlace, options: () => placeOptions(S.prio),
    onPick: (o) => { S.prio.push(o.value); render(); setTimeout(() => $("#place-in") && $("#place-in").focus(), 0); } });
  combo($("#worklang"), { id: "wl-in", placeholder: T.addWorkLang, empty: T.noPlace,
    options: () => LANG_CODES.filter((c) => !S.prio_languages.includes(c)).map((c) => ({ value: c, label: langName(c) })),
    onPick: (o) => { S.prio_languages.push(o.value); render(); } });
  const ci = combo($("#country"), { id: "country-in", label: T.country, placeholder: T.countryP, empty: T.noPlace,
    value: S.country ? countryName(S.country) : "",
    options: () => placeOptions(REGION_KEYS), onPick: (o) => { S.country = o.value; render(); } });
  ci.addEventListener("input", () => { if (!ci.value.trim()) S.country = ""; });
  const monto = $("#monto"), salr = $("#salr");
  monto.addEventListener("input", () => { const v = Math.min(parseInt(monto.value.replace(/\D/g, "") || "0", 10), 100000); monto.value = v || ""; S.min_salary = v; salr.value = Math.min(v, 8000); $("#saltxt").textContent = salText(); });
  salr.addEventListener("input", () => { S.min_salary = +salr.value; monto.value = S.min_salary; $("#saltxt").textContent = salText(); });
  const city = $("#city"); if (city) city.addEventListener("input", () => (S.city = city.value));
}
const salText = () => (S.min_salary ? `${S.min_salary.toLocaleString(S.lang)} ${T.perMonth}` : T.salAny);

function stepDelivery(c) {
  if (!S.folderTouched) S.folder = B.folders[S.lang] || B.folders.en;
  c.innerHTML = head(T.delH, T.delLead) + `<div class="grid"><div class="col">
    <section class="card"><h2><label for="folder">${esc(T.folderH)}</label></h2>
      <div style="display:flex;gap:8px"><div class="field" style="flex:1"><input id="folder" type="text" value="${esc(S.folder)}"></div><button type="button" class="btn" id="pickfolder">${esc(T.choose)}</button></div>
      <p class="hint">${esc(T.folderHint)}</p></section>
    <section class="card"><h2>${esc(T.notifyH)}</h2>${sw("notify", T.notify)}</section></div>
    <div class="col"><section class="card"><h2>${esc(T.whenH)}</h2>
      <div class="seg" role="group" style="align-self:flex-start"><button type="button" data-sched="every" aria-pressed="${S.schedMode === "every"}">${esc(T.every)}</button><button type="button" data-sched="at" aria-pressed="${S.schedMode === "at"}">${esc(T.at)}</button></div>
      ${S.schedMode === "every" ? `<div style="display:flex;align-items:center;gap:10px"><label for="every">${esc(T.everyL)}</label>
        <select class="sel" id="every" style="width:110px">${[1, 2, 3, 4, 6, 8, 10, 12, 24].map((h) => `<option${h === S.every ? " selected" : ""}>${h}</option>`).join("")}</select><span>${esc(T.hours)}</span></div>`
      : `<div id="addtime"></div><div class="tags">${S.at.map((t, i) => `<span class="tag">${t}<button type="button" data-act="rm" data-k="at" data-i="${i}" aria-label="✕">×</button></span>`).join("")}</div>`}
      <p class="hint">${esc(T.asleep)}</p></section></div></div>`;
  const folder = $("#folder");
  folder.addEventListener("input", () => { S.folder = folder.value; S.folderTouched = true; });
  $("#pickfolder").addEventListener("click", async () => { const r = await api("/api/folder", { start: S.folder }).catch(() => ({})); if (r.path) { S.folder = r.path; S.folderTouched = true; render(); } });
  const every = $("#every"); if (every) every.addEventListener("change", () => (S.every = +every.value));
  if ($("#addtime")) combo($("#addtime"), { id: "time-in", placeholder: T.addTime, empty: "—",
    options: () => TIMES.filter((t) => !S.at.includes(t)).map((t) => ({ value: t, label: t })),
    onPick: (o) => { S.at = S.at.concat([o.value]).sort(); render(); } });
}

function stepDone(c) {
  const row = (k, v) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`;
  const r = S.result, run = S.run;
  c.innerHTML = head(T.doneH, T.doneLead) + `<div class="grid"><section class="card"><dl class="sum">
    ${row(T.sumCv, S.cv ? S.cv.name : T.none)}${row(T.sumRoles, S.roles.join(", "))}
    ${row(T.sumModes, S.modes.map((m) => T.modes[m][0]).join(" > "))}${row(T.sumPlaces, S.prio.map((p) => countryName(p)).join(" > ") || T.none)}
    ${row(T.sumSal, salText())}${row(T.sumFolder, S.folder)}
    ${row(T.sumWhen, S.schedMode === "at" ? T.atTxt(S.at.join(", ")) : T.everyTxt(S.every))}${row(T.sumNotify, S.notify ? T.yes : T.no)}</dl></section>
    <section class="card" aria-live="polite">
      ${!r ? `<button type="button" class="btn primary" id="save">${esc(T.save)}</button>` : `<p class="ok" style="margin:0">${ICON.check} ${esc(r.schedule_error ? T.savedNoSched : T.saved)}</p>
        ${r.schedule_error ? `<p class="err">${esc(r.schedule_error)}</p>` : `<p class="hint">${esc(r.schedule || "")}</p>`}
        <div class="row-btns"><button type="button" class="btn primary" id="run"${run && run.state === "running" ? " disabled" : ""}>${esc(T.run)}</button>
        <button type="button" class="btn" id="openf">${esc(T.openFolder)}</button></div>
        ${run && run.state === "running" ? `<p class="row-btns" style="align-items:center;margin:0"><span class="spin"></span>${esc(T.running)}</p>` : ""}
        ${run && run.state === "done" ? `<p class="${run.pdf ? "ok" : "hint"}" style="margin:0">${esc(run.pdf ? T.runDone : T.runNone)}</p>` : ""}
        ${run && run.state === "error" ? `<p class="err">${esc(T.err)} ${esc(run.error)}</p>` : ""}`}
      ${S.error ? `<p class="err">${esc(T.err)} ${esc(S.error)}</p>` : ""}</section></div>`;
  const save = $("#save");
  if (save) save.addEventListener("click", async () => {
    save.disabled = true; save.textContent = T.saving; S.error = "";
    try { S.result = await api("/api/finish", payload()); } catch (e) { S.error = e.message; }
    render();
  });
  const runb = $("#run");
  if (runb) runb.addEventListener("click", async () => { S.run = await api("/api/run").catch((e) => ({ state: "error", error: e.message })); render(); poll(); });
  const of = $("#openf"); if (of) of.addEventListener("click", () => api("/api/open", { what: "folder", ...payload() }));
}
async function poll() {
  if (!S.run || S.run.state !== "running") return;
  await new Promise((r) => setTimeout(r, 1500));
  S.run = await api("/api/status").catch((e) => ({ state: "error", error: e.message }));
  if (S.step === 4) render();
  poll();
}
function payload() {
  const english = (code) => (code ? countryName(code, "en") : "");
  return {
    lang: S.lang, cv_file: S.cv ? S.cv.path : null, fields: S.fields, roles: S.roles, skills: S.skills, level: S.level,
    languages: Object.fromEntries(S.languages), country: english(S.country), city: S.city, modes: S.modes,
    min_salary: S.min_salary, include_without_salary: S.include_without_salary, prio_countries: S.prio.map((p) => (REGION_KEYS.includes(p) ? p : english(p))),
    prio_languages: S.prio_languages, usd: S.usd, pdf_folder: S.folder, every: S.every, at: S.schedMode === "at" ? S.at : null, notify: S.notify,
  };
}

// ------------------------------------------------------------- career-ops
async function careerOps() {
  const d = $("#modal");
  const cmds = "npx @santifer/career-ops init\ncd career-ops\nclaude";
  d.innerHTML = `<h2 style="margin:0 0 4px">career-ops</h2><p class="hint" style="margin:0 0 12px">${esc(T.by)}</p>
    <ul style="margin:0 0 12px;padding-left:20px">${T.coWhat.map((w) => `<li>${esc(w)}</li>`).join("")}</ul>
    <p style="margin:0 0 6px;font-weight:600" id="stars">${esc(T.coStarsNa)}</p><p class="hint" style="margin:0 0 14px">${esc(T.coNeeds)}</p>
    <p style="margin:0 0 6px">${esc(T.coHow)}</p><pre class="cmd">${esc(cmds)}</pre>
    <div class="row-btns" style="margin-top:14px"><button type="button" class="btn" id="cocopy">${esc(T.copy)}</button>
    <button type="button" class="btn" data-link="https://github.com/career-ops-hq/career-ops">GitHub</button>
    <button type="button" class="btn" data-link="https://nodejs.org">Node.js</button><span style="flex:1"></span><button type="button" class="btn primary" id="coclose">${esc(T.close)}</button></div>`;
  d.showModal();
  $("#coclose", d).addEventListener("click", () => d.close());
  $("#cocopy", d).addEventListener("click", async (e) => { try { await navigator.clipboard.writeText(cmds); e.target.textContent = T.copied; } catch (_) {} });
  d.querySelectorAll("[data-link]").forEach((b) => b.addEventListener("click", () => api("/api/link", { to: b.dataset.link })));
  const r = await api("/api/stars").catch(() => ({}));
  if (r.stars != null && $("#stars", d)) $("#stars", d).textContent = T.coStars(r.stars.toLocaleString(S.lang));
}

// ------------------------------------------------------------------ frame
const head = (h, lead) => `<p class="kicker">${esc(T.stepOf(S.step + 1, STEPS.length))}</p><h1>${esc(h)}</h1><p class="lead">${esc(lead)}</p>`;

function render() {
  T = I[S.lang];
  document.documentElement.lang = S.lang;
  document.documentElement.dataset.theme = S.theme;
  $("#side-note").textContent = T.note;
  document.querySelectorAll("[data-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.lang === S.lang)));
  const th = $("#theme"); th.innerHTML = S.theme === "dark" ? ICON.sun : ICON.moon; th.setAttribute("aria-label", S.theme === "dark" ? T.light : T.dark); th.title = th.getAttribute("aria-label");
  $("#steps").innerHTML = STEPS.map((st, i) => {
    const cls = i === S.step ? "now" : i < S.step ? "done" : "";
    return `<li><button type="button" class="${cls}" data-go="${i}"${i > S.step && !canReach(i) ? " disabled" : ""}${i === S.step ? ' aria-current="step"' : ""}>
      <span class="dot">${i < S.step ? ICON.check : i + 1}</span><span><span class="st-t">${esc(T.steps[i][0])}</span><span class="st-s">${esc(st.sub())}</span></span></button></li>`;
  }).join("");
  STEPS[S.step].draw($("#content"));
  const last = S.step === STEPS.length - 1;
  $("#foot").innerHTML = `<button type="button" class="btn" id="back"${S.step ? "" : " hidden"}>${esc(T.back)}</button><span id="ferr" class="err"></span>
    ${last ? `<button type="button" class="btn" id="bye"${S.result ? "" : " hidden"}>${esc(T.finish)}</button>` : `<button type="button" class="btn primary" id="next">${esc(T.nextTo(T.steps[S.step + 1][0]))}</button>`}`;
}
function canReach(i) { for (let k = 0; k < i; k++) if (STEPS[k].valid && STEPS[k].valid()) return false; return true; }
function commitTags() {
  const r = $("#in-roles"); if (r && r.value.trim()) { addRole(r.value, true); r.value = ""; }
  ["skills"].forEach((k) => { const el = $(`#in-${k}`); const v = el && el.value.trim(); if (v && !S[k].some((x) => norm(x) === norm(v))) S[k].push(v); });
}
function go(i) {
  commitTags();
  if (i > S.step) for (let k = S.step; k < i; k++) { const v = STEPS[k].valid && STEPS[k].valid(); if (v) { S.step = k; render(); $("#ferr").textContent = v; return; } }
  S.step = i; render(); window.scrollTo(0, 0); const h = $("h1"); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); }
}
function toast(msg) { const t = $("#toast"); t.textContent = msg; t.classList.add("show"); setTimeout(() => t.classList.remove("show"), 1600); }

document.addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (!b) return;
  if (b.dataset.lang) { S.lang = b.dataset.lang; localStorage.setItem("jr-lang", S.lang); render(); }
  else if (b.id === "theme") { S.theme = S.theme === "dark" ? "light" : "dark"; localStorage.setItem("jr-theme", S.theme); render(); }
  else if (b.dataset.go) go(+b.dataset.go);
  else if (b.id === "next") go(S.step + 1);
  else if (b.id === "back") go(S.step - 1);
  else if (b.id === "bye") { api("/api/quit"); $("#content").innerHTML = `<h1>${esc(T.bye)}</h1>`; $("#foot").innerHTML = ""; }
  else if (b.dataset.act) {
    const arr = S[b.dataset.k], i = +b.dataset.i;
    if (b.dataset.act === "rm") arr.splice(i, 1);
    else { const j = i + (b.dataset.act === "up" ? -1 : 1); if (j >= 0 && j < arr.length) [arr[i], arr[j]] = [arr[j], arr[i]]; }
    render();
  }
  else if (b.dataset.field) { const f = b.dataset.field; S.fields = S.fields.includes(f) ? S.fields.filter((x) => x !== f) : S.fields.concat([f]); S.fieldsTouched = true; render(); }
  else if (b.dataset.addrole) { addRole(b.dataset.addrole); }
  else if (b.dataset.fix) { const fx = S.roleFix; if (fx && b.dataset.fix === "use") { const i = S.roles.indexOf(fx.from); if (i >= 0) S.roles[i] = fx.to; autoFields(); } S.roleFix = null; render(); }
  else if (b.dataset.mode) { const m = b.dataset.mode; S.modes = S.modes.includes(m) ? S.modes.filter((x) => x !== m) : S.modes.concat([m]); render(); }
  else if (b.dataset.switch) { S[b.dataset.switch] = !S[b.dataset.switch]; b.setAttribute("aria-checked", String(S[b.dataset.switch])); }
  else if (b.dataset.sal) { S.min_salary = Math.max(0, Math.min(100000, S.min_salary + +b.dataset.sal)); render(); }
  else if (b.dataset.sched) { S.schedMode = b.dataset.sched; render(); }
});
document.addEventListener("keydown", (e) => {
  const key = e.target.dataset && e.target.dataset.tags;
  if (!key || (e.key !== "Enter" && e.key !== ",")) return;
  e.preventDefault();
  const v = e.target.value.trim().replace(/,$/, "");
  if (v && !S[key].some((x) => norm(x) === norm(v))) S[key].push(v);
  render(); const again = $(`#in-${key}`); if (again) again.focus();
});
document.addEventListener("change", (e) => { const i = e.target.dataset && e.target.dataset.langlvl; if (i != null) S.languages[+i][1] = e.target.value; });

(async function start() {
  S.theme = localStorage.getItem("jr-theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  try { B = await api("/api/boot"); } catch (e) { document.body.textContent = "job-radar: " + e.message; return; }
  S.lang = localStorage.getItem("jr-lang") || (B.lang === "en" ? "en" : "es");
  T = I[S.lang];
  if (S.lang === "en") { S.languages = [["en", "native"]]; S.prio_languages = ["en"]; }
  render();
})();
