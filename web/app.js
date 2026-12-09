"use strict";
// ---------------------------------------------------------------------------
// Texts
// ---------------------------------------------------------------------------
const I18N = {
  en: {
    cvDrop: "Drop your CV here or click to choose a file", cvTypes: "PDF, Word (.docx), image (PNG, JPG, WebP), .txt, .md or .tex · up to 10 MB · read only in this browser",
    cvReading: "Reading your CV in this browser…", cvOcr: "Reading the image (OCR)…", cvReadOk: "Text extracted. Check it, fix anything odd, then Save.",
    err_too_big: "The file is larger than 10 MB.", err_unsupported: "Unsupported file. Use PDF, .docx, PNG, JPG, WebP, .txt, .md or .tex.",
    err_old_doc: "Old .doc files are not supported: save it as .docx or PDF.", err_pdf_empty: "This PDF has no selectable text (it is a scan). Export it as an image and load that, or paste the text.",
    err_empty: "No text found in the file.", err_generic: "Could not read the file.",
    undoShort: "Undo", demoTag: "Demo", demoLink: "Demo job: the link only opens the job board. Real jobs from the bot link to the exact posting.",
    updated: "Updated", jobs: "jobs", shown: "shown", pipeline: "Application pipeline",
    search: "Search title, company, skill…", minScore: "Min. match", showClosed: "Show closed",
    export: "Export", import: "Import", sort_priority: "Sort by priority", sort_score: "Sort by match", sort_new: "Newest first",
    any_mode: "Any work mode", any_source: "Any source", remote: "Remote", hybrid: "Hybrid", onsite: "On-site", unknown: "Work mode not stated",
    status: "Status", priority: "Priority", high: "High", medium: "Medium", low: "Low",
    st_new: "New", st_saved: "Saved", st_applied: "Applied", st_interview: "Interview", st_offer: "Offer", st_rejected: "Rejected", st_discarded: "Discarded",
    have: "You have", missing: "Missing", inCv: "In your CV", addCv: "Add to CV", gaps: "Gaps",
    noSalary: "Salary not posted", noLangs: "No other language", match: "match",
    apply: "Apply", tailor: "Tailor CV", notes: "Notes", notesPh: "Contact, date, next step…",
    didApply: "Did you submit the application?", yesApplied: "Yes, mark as applied", notYet: "Not yet",
    markedAs: "Marked as", undo: "Undo", undone: "Change undone",
    empty: "No jobs match these filters.", demo: "Showing demo data: jobs.json was not found. Run the bot once (GitHub Actions) to fill it.",
    footer: "Your progress and your CV are stored only in this browser. Use Export to back up progress or move it to another device.",
    imported: "Progress imported.", posted: "Posted", month: "mo", year: "yr", hour: "h", week: "wk", day: "day",
    myCv: "My CV", cvPrivacy: "Stays in this browser. It is never uploaded or published.",
    cvPh: "Paste your CV here (Markdown or plain text). Use one line per bullet, starting with “- ”.",
    cvHint: "With your CV loaded, every job shows its ATS keyword match and a Tailor CV button.",
    cvLoad: "Load file", cvClear: "Remove CV", save: "Save", cvSaved: "CV saved in this browser.", cvRemoved: "CV removed.",
    cvLoaded: "CV loaded · ATS match shown on every job", cvNone: "Load your CV to see the ATS match of each job",
    atsMatch: "ATS keyword match", atsHint: "Share of the keywords in this posting that your CV mentions.",
    tipsTitle: "How to tailor it", draftTitle: "Tailored draft (only your own lines, reordered; keywords in bold)",
    copyCv: "Copy", downloadCv: "Download .md", copyPrompt: "Copy prompt for Claude", copied: "Copied to clipboard.",
    promptHint: "Paste the prompt into Claude (or use it with career-ops) to rewrite the bullets in XYZ form. It forbids inventing experience.",
    tipAdd: (s) => `You list ${s} as a skill but your CV never says where you used it. Add it inside an achievement: “Accomplished X, measured by Y, by doing Z with ${s.split(",")[0]}” (XYZ).`,
    tipTop: (s) => `Move the bullets that mention ${s} to the top of each role and use the posting's exact wording.`,
    tipGap: (s) => `Not in your profile: ${s}. Do not claim them. Mention related experience only if it is true, or treat them as what to learn next.`,
    tipTitle: (s) => `Put the job title (“${s}”) or its closest true equivalent in your headline or summary.`,
    noCvForTailor: "Load your CV first (My CV).",
  },
  es: {
    cvDrop: "Arrastra tu CV aquí o haz clic para elegir un archivo", cvTypes: "PDF, Word (.docx), imagen (PNG, JPG, WebP), .txt, .md o .tex · hasta 10 MB · se lee solo en este navegador",
    cvReading: "Leyendo tu CV en este navegador…", cvOcr: "Leyendo la imagen (OCR)…", cvReadOk: "Texto extraído. Revísalo, corrige lo raro y luego Guardar.",
    err_too_big: "El archivo pesa más de 10 MB.", err_unsupported: "Archivo no soportado. Usa PDF, .docx, PNG, JPG, WebP, .txt, .md o .tex.",
    err_old_doc: "Los .doc antiguos no se soportan: guárdalo como .docx o PDF.", err_pdf_empty: "Este PDF no tiene texto seleccionable (es un escaneo). Expórtalo como imagen y cárgala, o pega el texto.",
    err_empty: "No se encontró texto en el archivo.", err_generic: "No se pudo leer el archivo.",
    undoShort: "Deshacer", demoTag: "Demo", demoLink: "Oferta de ejemplo: el enlace solo abre el portal. Las ofertas reales del bot enlazan a la publicación exacta.",
    updated: "Actualizado", jobs: "ofertas", shown: "mostradas", pipeline: "Embudo de postulaciones",
    search: "Buscar título, empresa, skill…", minScore: "Match mínimo", showClosed: "Mostrar cerradas",
    export: "Exportar", import: "Importar", sort_priority: "Ordenar por prioridad", sort_score: "Ordenar por match", sort_new: "Más nuevas primero",
    any_mode: "Cualquier modalidad", any_source: "Cualquier fuente", remote: "Remoto", hybrid: "Híbrido", onsite: "Presencial", unknown: "Modalidad no indicada",
    status: "Estado", priority: "Prioridad", high: "Alta", medium: "Media", low: "Baja",
    st_new: "Nueva", st_saved: "Guardada", st_applied: "Postulé", st_interview: "Entrevista", st_offer: "Oferta", st_rejected: "Rechazada", st_discarded: "Descartada",
    have: "Tienes", missing: "Te falta", inCv: "En tu CV", addCv: "Agrega al CV", gaps: "Brechas",
    noSalary: "Sueldo no publicado", noLangs: "Sin otro idioma", match: "match",
    apply: "Postular", tailor: "Adaptar CV", notes: "Notas", notesPh: "Contacto, fecha, siguiente paso…",
    didApply: "¿Enviaste la postulación?", yesApplied: "Sí, marcar como postulada", notYet: "Todavía no",
    markedAs: "Marcada como", undo: "Deshacer", undone: "Cambio deshecho",
    empty: "Ninguna oferta coincide con estos filtros.", demo: "Mostrando datos de ejemplo: no se encontró jobs.json. Ejecuta el bot una vez (GitHub Actions) para llenarlo.",
    footer: "Tu progreso y tu CV se guardan solo en este navegador. Usa Exportar para respaldar el progreso o llevarlo a otro dispositivo.",
    imported: "Progreso importado.", posted: "Publicada", month: "mes", year: "año", hour: "h", week: "sem", day: "día",
    myCv: "Mi CV", cvPrivacy: "Se queda en este navegador. Nunca se sube ni se publica.",
    cvPh: "Pega tu CV aquí (Markdown o texto). Un logro por línea, empezando con “- ”.",
    cvHint: "Con tu CV cargado, cada oferta muestra su match ATS de palabras clave y un botón Adaptar CV.",
    cvLoad: "Cargar archivo", cvClear: "Quitar CV", save: "Guardar", cvSaved: "CV guardado en este navegador.", cvRemoved: "CV quitado.",
    cvLoaded: "CV cargado · match ATS en cada oferta", cvNone: "Carga tu CV para ver el match ATS de cada oferta",
    atsMatch: "Match ATS de palabras clave", atsHint: "Porcentaje de las palabras clave de la oferta que tu CV menciona.",
    tipsTitle: "Cómo adaptarlo", draftTitle: "Borrador adaptado (solo tus líneas, reordenadas; palabras clave en negrita)",
    copyCv: "Copiar", downloadCv: "Descargar .md", copyPrompt: "Copiar prompt para Claude", copied: "Copiado al portapapeles.",
    promptHint: "Pega el prompt en Claude (o úsalo con career-ops) para reescribir los logros con el método XYZ. Prohíbe inventar experiencia.",
    tipAdd: (s) => `Tienes ${s} en tu perfil pero tu CV no dice dónde lo usaste. Agrégalo dentro de un logro: “Logré X, medido por Y, haciendo Z con ${s.split(",")[0]}” (XYZ).`,
    tipTop: (s) => `Sube los logros que mencionan ${s} al inicio de cada puesto y usa las mismas palabras de la oferta.`,
    tipGap: (s) => `No está en tu perfil: ${s}. No lo pongas. Menciona experiencia relacionada solo si es real, o tómalo como lo próximo que aprender.`,
    tipTitle: (s) => `Pon el título del puesto (“${s}”) o su equivalente real más cercano en tu titular o resumen.`,
    noCvForTailor: "Primero carga tu CV (Mi CV).",
  },
  pt: {
    cvDrop: "Arraste seu CV aqui ou clique para escolher um arquivo", cvTypes: "PDF, Word (.docx), imagem (PNG, JPG, WebP), .txt, .md ou .tex · até 10 MB · lido só neste navegador",
    cvReading: "Lendo seu CV neste navegador…", cvOcr: "Lendo a imagem (OCR)…", cvReadOk: "Texto extraído. Revise, corrija o que estiver estranho e clique em Salvar.",
    err_too_big: "O arquivo tem mais de 10 MB.", err_unsupported: "Arquivo não suportado. Use PDF, .docx, PNG, JPG, WebP, .txt, .md ou .tex.",
    err_old_doc: "Arquivos .doc antigos não são suportados: salve como .docx ou PDF.", err_pdf_empty: "Este PDF não tem texto selecionável (é um scan). Exporte como imagem e carregue, ou cole o texto.",
    err_empty: "Nenhum texto encontrado.", err_generic: "Não foi possível ler o arquivo.",
    undoShort: "Desfazer", demoTag: "Demo", demoLink: "Vaga de exemplo: o link só abre o portal. As vagas reais do bot levam à publicação exata.",
    updated: "Atualizado", jobs: "vagas", shown: "exibidas", pipeline: "Funil de candidaturas",
    search: "Buscar título, empresa, skill…", minScore: "Match mínimo", showClosed: "Mostrar encerradas",
    export: "Exportar", import: "Importar", sort_priority: "Ordenar por prioridade", sort_score: "Ordenar por match", sort_new: "Mais novas primeiro",
    any_mode: "Qualquer modalidade", any_source: "Qualquer fonte", remote: "Remoto", hybrid: "Híbrido", onsite: "Presencial", unknown: "Modalidade não informada",
    status: "Status", priority: "Prioridade", high: "Alta", medium: "Média", low: "Baixa",
    st_new: "Nova", st_saved: "Salva", st_applied: "Candidatei", st_interview: "Entrevista", st_offer: "Oferta", st_rejected: "Recusada", st_discarded: "Descartada",
    have: "Você tem", missing: "Falta", inCv: "No seu CV", addCv: "Adicione ao CV", gaps: "Lacunas",
    noSalary: "Salário não informado", noLangs: "Sem outro idioma", match: "match",
    apply: "Candidatar", tailor: "Adaptar CV", notes: "Notas", notesPh: "Contato, data, próximo passo…",
    didApply: "Você enviou a candidatura?", yesApplied: "Sim, marcar como enviada", notYet: "Ainda não",
    markedAs: "Marcada como", undo: "Desfazer", undone: "Alteração desfeita",
    empty: "Nenhuma vaga com esses filtros.", demo: "Mostrando dados de exemplo: jobs.json não encontrado. Rode o bot uma vez (GitHub Actions).",
    footer: "Seu progresso e seu CV ficam só neste navegador. Use Exportar para fazer backup do progresso ou levá-lo a outro dispositivo.",
    imported: "Progresso importado.", posted: "Publicada", month: "mês", year: "ano", hour: "h", week: "sem", day: "dia",
    myCv: "Meu CV", cvPrivacy: "Fica neste navegador. Nunca é enviado nem publicado.",
    cvPh: "Cole seu CV aqui (Markdown ou texto). Uma conquista por linha, começando com “- ”.",
    cvHint: "Com o CV carregado, cada vaga mostra o match ATS de palavras-chave e um botão Adaptar CV.",
    cvLoad: "Carregar arquivo", cvClear: "Remover CV", save: "Salvar", cvSaved: "CV salvo neste navegador.", cvRemoved: "CV removido.",
    cvLoaded: "CV carregado · match ATS em cada vaga", cvNone: "Carregue seu CV para ver o match ATS de cada vaga",
    atsMatch: "Match ATS de palavras-chave", atsHint: "Parte das palavras-chave da vaga que seu CV menciona.",
    tipsTitle: "Como adaptar", draftTitle: "Rascunho adaptado (só suas linhas, reordenadas; palavras-chave em negrito)",
    copyCv: "Copiar", downloadCv: "Baixar .md", copyPrompt: "Copiar prompt para Claude", copied: "Copiado.",
    promptHint: "Cole o prompt no Claude (ou use com career-ops) para reescrever as conquistas no método XYZ. Ele proíbe inventar experiência.",
    tipAdd: (s) => `Você tem ${s} no perfil, mas o CV não diz onde usou. Adicione dentro de uma conquista: “Alcancei X, medido por Y, fazendo Z com ${s.split(",")[0]}” (XYZ).`,
    tipTop: (s) => `Coloque as conquistas que mencionam ${s} no topo de cada cargo, com as mesmas palavras da vaga.`,
    tipGap: (s) => `Fora do seu perfil: ${s}. Não declare. Cite experiência relacionada só se for real, ou trate como próximo aprendizado.`,
    tipTitle: (s) => `Coloque o título da vaga (“${s}”) ou o equivalente real mais próximo no seu título ou resumo.`,
    noCvForTailor: "Carregue seu CV primeiro (Meu CV).",
  },
};
const STATUSES = ["new", "saved", "applied", "interview", "offer", "rejected", "discarded"];
const STATUS_COLOR = { new: "var(--faint)", saved: "var(--info)", applied: "var(--brand)", interview: "#7c3aed", offer: "var(--good)", rejected: "var(--bad)", discarded: "var(--line-2)" };
const CLOSED = new Set(["rejected", "discarded"]);
const PRIORITY_RANK = { high: 3, medium: 2, low: 1 };
const STORE_KEY = "job-radar:progress:v1";
const CV_KEY = "job-radar:cv:v1";

// ---------------------------------------------------------------------------
// State
// ---------------------------------------------------------------------------
let lang = localStorage.getItem("job-radar:lang") || (navigator.language || "en").slice(0, 2);
if (!I18N[lang]) lang = "en";
let jobs = [], vocab = {}, updatedAt = null, isDemo = false, statusFilter = null;
let progress = JSON.parse(localStorage.getItem(STORE_KEY) || "{}");
let cvText = localStorage.getItem(CV_KEY) || "";
const pendingApply = new Set();
const openNotes = new Set();

const $ = (id) => document.getElementById(id);
const t = (k) => I18N[lang][k] ?? I18N.en[k] ?? k;
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const icon = (id) => `<svg class="i"><use href="#i-${id}"/></svg>`;
const save = () => localStorage.setItem(STORE_KEY, JSON.stringify(progress));
const autoPriority = (j) => (j.score >= 70 ? "high" : j.score >= 45 ? "medium" : "low");
const stateOf = (j) => ({ status: "new", priority: autoPriority(j), notes: "", ...(progress[j.key] || {}) });

function setState(key, patch, { undoable = true } = {}) {
  const before = progress[key] ? { ...progress[key] } : null;
  if (patch.status) patch = { ...patch, prev: before ? { ...before } : { status: "new" } };
  progress[key] = { ...(progress[key] || {}), ...patch, updated_at: new Date().toISOString() };
  save();
  render();
  if (undoable && patch.status) {
    toast(`${t("markedAs")} “${t("st_" + patch.status)}”`, () => {
      if (before) progress[key] = before; else delete progress[key];
      save(); render(); toast(t("undone"));
    });
  }
}

function toast(text, onUndo) {
  const el = document.createElement("div");
  el.className = "toast";
  el.innerHTML = `<span>${esc(text)}</span>${onUndo ? `<button type="button">${t("undo")}</button>` : ""}`;
  if (onUndo) el.querySelector("button").addEventListener("click", () => { el.remove(); onUndo(); });
  $("toasts").appendChild(el);
  setTimeout(() => el.remove(), onUndo ? 8000 : 3000);
}

// ---------------------------------------------------------------------------
// CV analysis (all in the browser; mirrors src/job_radar/tailor.py)
// ---------------------------------------------------------------------------
const norm = (s) => String(s || "").normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();
const reEsc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const has = (hayNorm, term) => new RegExp(`(?<![a-z0-9])${reEsc(norm(term))}(?![a-z0-9])`).test(hayNorm);
const aliasesOf = (k) => vocab[k] || [k];

function atsReport(j) {
  if (!cvText) return null;
  const cv = norm(cvText);
  const keywords = (j.keywords && j.keywords.length ? j.keywords : [...(j.matched_skills || []), ...(j.missing_skills || [])]);
  const mine = new Set(j.matched_skills || []);
  const inCv = keywords.filter((k) => aliasesOf(k).some((a) => has(cv, a)));
  const add = keywords.filter((k) => !inCv.includes(k) && mine.has(k));
  const gaps = keywords.filter((k) => !inCv.includes(k) && !mine.has(k));
  const score = keywords.length ? Math.round((100 * inCv.length) / keywords.length) : 0;
  const tips = [];
  if (add.length) tips.push(t("tipAdd")(add.slice(0, 5).join(", ")));
  if (inCv.length) tips.push(t("tipTop")(inCv.slice(0, 4).join(", ")));
  if (gaps.length) tips.push(t("tipGap")(gaps.slice(0, 5).join(", ")));
  if (j.title) tips.push(t("tipTitle")(j.title));
  return { score, keywords, inCv, add, gaps, tips };
}

function tailoredMarkdown(j, rep) {
  const terms = rep.keywords.map(aliasesOf);
  const rel = (line) => { const n = norm(line); return terms.filter((al) => al.some((a) => has(n, a))).length; };
  const bold = (line) => rep.inCv.slice().sort((a, b) => b.length - a.length).reduce(
    (l, w) => l.replace(new RegExp(`(?<![\\w*])(${reEsc(w)})(?![\\w*])`, "i"), "**$1**"), line);
  const out = [], block = [];
  const flush = () => {
    block.map((l, i) => [l, i]).sort((a, b) => rel(b[0]) - rel(a[0]) || a[1] - b[1]).forEach(([l]) => out.push(bold(l)));
    block.length = 0;
  };
  for (const line of cvText.split(/\r?\n/)) {
    if (/^\s*[-*+]\s+/.test(line)) block.push(line); else { flush(); out.push(line); }
  }
  flush();
  return out.join("\n").trim() + "\n";
}

function claudePrompt(j, rep) {
  return `You tailor CVs to one job posting. Hard rules:
- Never invent employers, titles, dates, degrees, numbers, tools or achievements. Use only facts in the CV.
- Rewrite bullets as achievements (XYZ: accomplished X, measured by Y, by doing Z; or CAR). Keep real numbers; do not create new ones.
- Use the posting's exact wording for skills I really have (IN_CV and ADD). Never list GAPS as skills.
- ATS-friendly Markdown: one column, plain headings (Summary, Experience, Education, Skills), no tables or emojis.
- Write in the language of the job posting. Return only the CV, then 3 interview questions I should prepare with the STAR method.

JOB: ${j.title} at ${j.company || "?"}
URL: ${j.url}
(Open the URL and read the full posting first.)
KEYWORDS: ${rep.keywords.join(", ")}
IN_CV: ${rep.inCv.join(", ") || "-"}
ADD: ${rep.add.join(", ") || "-"}
GAPS: ${rep.gaps.join(", ") || "-"}

MY CV:
${cvText}`;
}

// ---------------------------------------------------------------------------
// Rendering
// ---------------------------------------------------------------------------
function applyStaticTexts() {
  document.documentElement.lang = lang;
  $("lang").value = lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => (el.textContent = t(el.dataset.i18n)));
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => (el.placeholder = t(el.dataset.i18nPlaceholder)));
  const mode = $("modality").value, src = $("source").value, sort = $("sort").value || "priority";
  $("modality").innerHTML = `<option value="">${t("any_mode")}</option>` +
    ["remote", "hybrid", "onsite", "unknown"].map((m) => `<option value="${m}">${t(m)}</option>`).join("");
  const sources = [...new Set(jobs.map((j) => j.source.split(":")[0]))].sort();
  $("source").innerHTML = `<option value="">${t("any_source")}</option>` + sources.map((s) => `<option>${esc(s)}</option>`).join("");
  $("sort").innerHTML = ["priority", "score", "new"].map((s) => `<option value="${s}">${t("sort_" + s)}</option>`).join("");
  $("modality").value = mode; $("source").value = src; $("sort").value = sort;
}

function salary(j) {
  if (!j.salary_min && !j.salary_max) return "";
  const fmt = (n) => Number(n).toLocaleString(lang, { maximumFractionDigits: 0 });
  const rng = j.salary_min && j.salary_max && j.salary_min !== j.salary_max ? `${fmt(j.salary_min)}–${fmt(j.salary_max)}` : fmt(j.salary_max || j.salary_min);
  return `${rng} ${j.salary_currency || ""}${j.salary_period ? " / " + t(j.salary_period) : ""}`;
}

function visibleJobs() {
  const q = $("q").value.trim().toLowerCase();
  const mode = $("modality").value, src = $("source").value, min = +$("minScore").value;
  const showClosed = $("showClosed").checked;
  const list = jobs.filter((j) => {
    const st = stateOf(j);
    if (statusFilter && st.status !== statusFilter) return false;
    if (!statusFilter && !showClosed && CLOSED.has(st.status)) return false;
    if (mode && j.modality !== mode) return false;
    if (src && j.source.split(":")[0] !== src) return false;
    if (j.score < min) return false;
    if (q) {
      const hay = [j.title, j.company, j.location, ...(j.keywords || []), ...(j.matched_skills || []), ...(j.missing_skills || []), st.notes].join(" ").toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
  const sort = $("sort").value || "priority";
  const newest = (j) => j.posted_at || j.first_seen || "";
  list.sort((a, b) => {
    if (sort === "score") return b.score - a.score;
    if (sort === "new") return newest(b).localeCompare(newest(a));
    return PRIORITY_RANK[stateOf(b).priority] - PRIORITY_RANK[stateOf(a).priority] || b.score - a.score;
  });
  return list;
}

function renderStats() {
  const counts = Object.fromEntries(STATUSES.map((s) => [s, 0]));
  jobs.forEach((j) => counts[stateOf(j).status]++);
  $("stats").innerHTML = STATUSES.map((s) =>
    `<button type="button" class="kpi ${statusFilter === s ? "on" : ""}" style="--c:${STATUS_COLOR[s]}" data-status="${s}" aria-pressed="${statusFilter === s}"><b>${counts[s]}</b><span>${t("st_" + s)}</span></button>`).join("");
}

function card(j) {
  const st = stateOf(j);
  const ring = j.score >= 70 ? "hi" : j.score >= 45 ? "mid" : "";
  const langs = Object.entries(j.languages || {}).map(([k, v]) => `${k.toUpperCase()} ${v}`).join(", ");
  const posted = j.posted_at ? new Date(j.posted_at).toLocaleDateString(lang, { day: "numeric", month: "short" }) : "";
  const chips = (arr, kind) => (arr || []).map((s) => `<span class="chip ${kind}">${esc(s)}</span>`).join("");
  const money = salary(j);
  const rep = atsReport(j);
  const skills = rep
    ? `<div class="row"><span class="lbl">ATS ${rep.score}%</span>${chips(rep.inCv, "have")}${chips(rep.add, "add")}${chips(rep.gaps, "gap")}</div>`
    : `${j.matched_skills?.length ? `<div class="row"><span class="lbl">${t("have")}</span>${chips(j.matched_skills, "have")}</div>` : ""}
       ${j.missing_skills?.length ? `<div class="row"><span class="lbl">${t("missing")}</span>${chips(j.missing_skills, "gap")}</div>` : ""}`;
  const notesOpen = openNotes.has(j.key) || st.notes;
  return `
  <article class="card ${CLOSED.has(st.status) ? "dim" : ""}" data-key="${esc(j.key)}">
    <div class="ring ${ring}" style="--p:${j.score}" title="${t("match")}"><div><span>${j.score}<small>${t("match")}</small></span></div></div>
    <div>
      <h3 class="title"><a href="${esc(j.url)}" target="_blank" rel="noopener noreferrer">${esc(j.title)}</a></h3>
      <div class="company"><b>${esc(j.company || "—")}</b> · <span class="st-badge"><span class="dot" style="--c:${STATUS_COLOR[st.status]}"></span>${t("st_" + st.status)}</span>${st.status !== "new" || st.prev ? `<button type="button" class="undo" data-undo title="${esc(t("st_" + (st.prev?.status || "new")))}">↶ ${t("undoShort")}</button>` : ""}</div>
      <div class="meta">
        <span class="tag ${j.modality === "remote" ? "remote" : ""}">${icon("home")}${t(j.modality)}</span>
        ${j.location ? `<span class="tag">${icon("pin")}${esc(j.location)}</span>` : ""}
        <span class="tag money">${icon("cash")}${esc(money || t("noSalary"))}</span>
        <span class="tag">${icon("lang")}${esc(langs || t("noLangs"))}</span>
        ${posted ? `<span class="tag">${icon("clock")}${posted}</span>` : ""}
        <span class="tag">${esc(j.source)}</span>
        ${isDemo ? `<span class="tag demo" title="${esc(t("demoLink"))}">${t("demoTag")}</span>` : ""}
      </div>
      <div class="skills">${skills}</div>
    </div>
    <div class="side">
      <a class="btn primary" href="${esc(j.url)}" target="_blank" rel="noopener noreferrer" data-apply>${t("apply")} ${icon("ext")}</a>
      <button type="button" class="btn" data-tailor>${icon("doc")} ${t("tailor")}</button>
      <select data-field="status" aria-label="${t("status")}">${STATUSES.map((s) => `<option value="${s}" ${s === st.status ? "selected" : ""}>${t("status")}: ${t("st_" + s)}</option>`).join("")}</select>
      <select data-field="priority" aria-label="${t("priority")}">${["high", "medium", "low"].map((p) => `<option value="${p}" ${p === st.priority ? "selected" : ""}>${t("priority")}: ${t(p)}</option>`).join("")}</select>
      <button type="button" class="btn ghost sm" data-notes>${icon("note")} ${t("notes")}</button>
    </div>
    ${pendingApply.has(j.key) ? `<div class="confirm"><span>${t("didApply")}</span><span class="spacer"></span>
      <button type="button" class="btn primary sm" data-confirm="yes">${t("yesApplied")}</button>
      <button type="button" class="btn sm" data-confirm="no">${t("notYet")}</button></div>` : ""}
    ${notesOpen ? `<div class="notes"><textarea data-field="notes" placeholder="${esc(t("notesPh"))}">${esc(st.notes)}</textarea></div>` : ""}
  </article>`;
}

function render() {
  renderStats();
  const list = visibleJobs();
  $("list").innerHTML = list.length ? list.map(card).join("") : `<div class="empty">${t("empty")}</div>`;
  $("updated").textContent = updatedAt ? `${t("updated")} ${new Date(updatedAt).toLocaleString(lang, { dateStyle: "medium", timeStyle: "short" })}` : "";
  $("count").textContent = `${list.length} ${t("shown")} · ${jobs.length} ${t("jobs")}`;
  $("cvState").textContent = cvText ? t("cvLoaded") : t("cvNone");
  $("minScoreVal").textContent = $("minScore").value;
  $("notice").innerHTML = isDemo ? `<div class="banner warn">${t("demo")} ${t("demoLink")}</div>` : "";
}

// ---------------------------------------------------------------------------
// Tailor dialog
// ---------------------------------------------------------------------------
let current = null;
function openTailor(j) {
  if (!cvText) { toast(t("noCvForTailor")); openCv(); return; }
  const rep = atsReport(j);
  const md = tailoredMarkdown(j, rep);
  current = { j, rep, md };
  $("tlTitle").textContent = `${t("tailor")} · ${j.title}`;
  $("tlSub").textContent = `${j.company || ""} · ${j.url}`;
  const chips = (arr, kind) => arr.length ? arr.map((s) => `<span class="chip ${kind}">${esc(s)}</span>`).join("") : `<span class="muted">—</span>`;
  $("tlBody").innerHTML = `
    <div style="display:flex;gap:16px;align-items:center">
      <div class="ring ${rep.score >= 70 ? "hi" : rep.score >= 45 ? "mid" : ""}" style="--p:${rep.score}"><div><span>${rep.score}%</span></div></div>
      <div><div style="font-weight:650">${t("atsMatch")}</div><div class="muted">${t("atsHint")}</div></div>
    </div>
    <div class="grid3">
      <div class="box"><h4>${t("inCv")}</h4><div class="chips">${chips(rep.inCv, "have")}</div></div>
      <div class="box"><h4>${t("addCv")}</h4><div class="chips">${chips(rep.add, "add")}</div></div>
      <div class="box"><h4>${t("gaps")}</h4><div class="chips">${chips(rep.gaps, "gap")}</div></div>
    </div>
    <div><div style="font-weight:650;margin-bottom:4px">${t("tipsTitle")}</div><ul class="tips">${rep.tips.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></div>
    <div><div style="font-weight:650;margin-bottom:6px">${t("draftTitle")}</div><textarea class="mono" id="tlText" spellcheck="false">${esc(md)}</textarea></div>
    <div class="banner info">${icon("spark")}<span>${t("promptHint")}</span></div>`;
  $("tlDlg").showModal();
}

async function copy(text) {
  try { await navigator.clipboard.writeText(text); }
  catch { const ta = Object.assign(document.createElement("textarea"), { value: text }); document.body.appendChild(ta); ta.select(); document.execCommand("copy"); ta.remove(); }
  toast(t("copied"));
}
const slug = (s) => norm(s).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60);

function openCv() { $("cvText").value = cvText; $("cvStatus").textContent = ""; $("cvDlg").showModal(); }

// ---------------------------------------------------------------------------
// Events
// ---------------------------------------------------------------------------
$("stats").addEventListener("click", (e) => {
  const el = e.target.closest(".kpi");
  if (!el) return;
  statusFilter = statusFilter === el.dataset.status ? null : el.dataset.status;
  render();
});
$("list").addEventListener("change", (e) => {
  const field = e.target.dataset.field;
  const key = e.target.closest(".card")?.dataset.key;
  if (field && key && field !== "notes") setState(key, { [field]: e.target.value }, { undoable: field === "status" });
});
$("list").addEventListener("input", (e) => {
  if (e.target.dataset.field !== "notes") return;
  const key = e.target.closest(".card").dataset.key;
  progress[key] = { ...(progress[key] || {}), notes: e.target.value, updated_at: new Date().toISOString() };
  save(); // no re-render while typing
});
$("list").addEventListener("click", (e) => {
  const cardEl = e.target.closest(".card");
  if (!cardEl) return;
  const key = cardEl.dataset.key;
  const job = jobs.find((j) => j.key === key);
  if (e.target.closest("[data-apply]")) {
    // The link itself opens the job in a new tab; we only ask afterwards, nothing is marked automatically.
    const st = stateOf(job).status;
    if (st === "new" || st === "saved") { pendingApply.add(key); setTimeout(render, 0); }
    return;
  }
  const confirm = e.target.closest("[data-confirm]");
  if (confirm) {
    pendingApply.delete(key);
    if (confirm.dataset.confirm === "yes") setState(key, { status: "applied", applied_at: new Date().toISOString() });
    else render();
    return;
  }
  if (e.target.closest("[data-undo]")) {
    const prev = progress[key]?.prev || (stateOf(job).status !== "new" ? { ...progress[key], status: "new", prev: undefined } : null);
    if (prev) { progress[key] = { ...prev, prev: prev.prev, updated_at: new Date().toISOString() }; if (!progress[key].prev) delete progress[key].prev; save(); render(); toast(t("undone")); }
    return;
  }
  if (e.target.closest("[data-tailor]")) return openTailor(job);
  if (e.target.closest("[data-notes]")) {
    openNotes.has(key) ? openNotes.delete(key) : openNotes.add(key);
    render();
    if (openNotes.has(key)) document.querySelector(`.card[data-key="${CSS.escape(key)}"] textarea`)?.focus();
  }
});
["q", "modality", "source", "minScore", "sort", "showClosed"].forEach((id) => $(id).addEventListener("input", render));
$("lang").addEventListener("change", () => { lang = $("lang").value; localStorage.setItem("job-radar:lang", lang); applyStaticTexts(); render(); });
$("export").addEventListener("click", () => {
  const blob = new Blob([JSON.stringify({ exported_at: new Date().toISOString(), progress }, null, 1)], { type: "application/json" });
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: `job-radar-progress-${new Date().toISOString().slice(0, 10)}.json` });
  a.click();
  URL.revokeObjectURL(a.href);
});
$("importBtn").addEventListener("click", () => $("importFile").click());
$("importFile").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const data = JSON.parse(await file.text());
  progress = { ...progress, ...(data.progress || data) };
  save(); render(); toast(t("imported"));
});
document.querySelectorAll("dialog [data-close]").forEach((b) => b.addEventListener("click", () => b.closest("dialog").close()));
document.querySelectorAll("dialog").forEach((d) => d.addEventListener("click", (e) => { if (e.target === d) d.close(); }));
$("cvBtn").addEventListener("click", openCv);
$("cvLoad").addEventListener("click", () => $("cvFile").click());
async function loadCvFile(file) {
  if (!file) return;
  const status = $("cvStatus");
  status.textContent = t("cvReading");
  try {
    const { text } = await CVFile.read(file, (pct) => (status.textContent = `${t("cvOcr")} ${pct}%`));
    $("cvText").value = text; // plain text only, never rendered as HTML
    status.textContent = t("cvReadOk");
  } catch (err) {
    const key = "err_" + String(err.message).replace(/-/g, "_");
    status.textContent = I18N.en[key] ? t(key) : t("err_generic");
    console.warn("CV file:", err);
  } finally {
    $("cvFile").value = "";
  }
}
$("cvFile").addEventListener("change", (e) => loadCvFile(e.target.files[0]));
$("cvDrop").addEventListener("click", () => $("cvFile").click());
["dragenter", "dragover"].forEach((ev) => $("cvDrop").addEventListener(ev, (e) => { e.preventDefault(); $("cvDrop").classList.add("over"); }));
["dragleave", "drop"].forEach((ev) => $("cvDrop").addEventListener(ev, (e) => { e.preventDefault(); $("cvDrop").classList.remove("over"); }));
$("cvDrop").addEventListener("drop", (e) => loadCvFile(e.dataTransfer.files[0]));
$("cvSave").addEventListener("click", () => {
  cvText = $("cvText").value.trim();
  cvText ? localStorage.setItem(CV_KEY, cvText) : localStorage.removeItem(CV_KEY);
  $("cvDlg").close(); render(); toast(cvText ? t("cvSaved") : t("cvRemoved"));
});
$("cvClear").addEventListener("click", () => { $("cvText").value = ""; });
$("tlCopy").addEventListener("click", () => copy($("tlText").value));
$("tlPrompt").addEventListener("click", () => copy(claudePrompt(current.j, current.rep)));
$("tlDownload").addEventListener("click", () => {
  const blob = new Blob([$("tlText").value], { type: "text/markdown" });
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: `cv-${slug(current.j.company + "-" + current.j.title)}.md` });
  a.click();
  URL.revokeObjectURL(a.href);
});

// ---------------------------------------------------------------------------
// Load data
// ---------------------------------------------------------------------------
async function load() {
  let data;
  try {
    const r = await fetch("jobs.json", { cache: "no-store" });
    if (!r.ok) throw new Error(r.status);
    data = await r.json();
  } catch {
    data = await (await fetch("jobs.sample.json")).json();
    isDemo = true;
  }
  jobs = data.jobs || [];
  vocab = data.vocab || {};
  updatedAt = data.updated_at;
  applyStaticTexts();
  render();
}
load();
