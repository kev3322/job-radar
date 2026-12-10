"""Job titles people type, in Spanish, English and Portuguese, grouped by career field.

Used by the setup assistant to
  * suggest titles while the person types (autocomplete);
  * catch typos and glued words ("enfermeraa", "auxiliarcontable") with a "did you mean ...?";
  * guess the career field from the titles when the person did not pick one.

The search itself always uses what the person finally writes: a title missing here still works.
`webui/app.js` has the same matching logic in JavaScript (`suggestRole`); keep them in sync.
"""

from __future__ import annotations

from .text import normalize

TITLES: dict[str, list[str]] = {
    "tech": [
        "desarrollador backend", "desarrollador frontend", "desarrollador full stack", "programador", "analista programador",
        "analista de datos", "científico de datos", "ingeniero de datos", "analista QA", "tester", "soporte técnico",
        "técnico de soporte", "analista de ciberseguridad", "administrador de redes", "administrador de sistemas",
        "ingeniero de software", "desarrollador web", "desarrollador móvil", "ingeniero DevOps", "analista de sistemas",
        "backend developer", "frontend developer", "full stack developer", "software engineer", "data analyst",
        "data scientist", "data engineer", "QA engineer", "QA tester", "IT support", "help desk", "cybersecurity analyst",
        "DevOps engineer", "mobile developer", "web developer", "desenvolvedor backend", "desenvolvedor frontend",
        "analista de dados", "suporte técnico", "engenheiro de software",
    ],
    "health": [
        "enfermera", "enfermero", "técnica en enfermería", "técnico en enfermería", "licenciada en enfermería",
        "enfermera asistencial", "auxiliar de enfermería", "médico", "médico general", "químico farmacéutico",
        "farmacéutico", "técnico de farmacia", "auxiliar de farmacia", "fisioterapeuta", "tecnólogo médico",
        "odontólogo", "asistente dental", "obstetra", "nutricionista", "paramédico", "cuidador", "cuidadora",
        "nurse", "registered nurse", "nursing assistant", "pharmacist", "medical assistant", "physiotherapist",
        "dentist", "caregiver", "enfermeiro", "enfermeira", "técnico de enfermagem", "farmacêutico", "cuidador de idosos",
    ],
    "sales_marketing": [
        "vendedor", "vendedora", "ejecutivo de ventas", "ejecutiva de ventas", "asesor comercial", "asesora comercial",
        "ejecutivo comercial", "representante de ventas", "promotor de ventas", "jefe de ventas", "community manager",
        "asistente de marketing", "analista de marketing", "especialista en marketing digital", "telemarketing",
        "trade marketing", "key account manager", "sales executive", "account manager", "sales representative",
        "marketing assistant", "marketing analyst", "digital marketing specialist", "vendedor externo",
        "executivo de vendas", "consultor comercial", "analista de marketing digital",
    ],
    "customer_service": [
        "atención al cliente", "asesor de atención al cliente", "agente de call center", "teleoperador",
        "teleoperadora", "operador de call center", "recepcionista", "cajero", "cajera", "ejecutivo de servicio al cliente",
        "soporte al cliente", "customer service representative", "call center agent", "customer support",
        "customer success", "receptionist", "cashier", "atendente", "operador de telemarketing", "recepcionista bilingüe",
    ],
    "finance_accounting": [
        "contador", "contadora", "contador público", "asistente contable", "auxiliar contable", "analista contable",
        "analista financiero", "analista de finanzas", "auditor", "auditor interno", "asistente de tesorería",
        "analista de tesorería", "asistente de facturación", "analista de créditos", "analista de cobranzas",
        "analista tributario", "controller", "accountant", "accounting assistant", "financial analyst",
        "accounts payable", "bookkeeper", "contador", "auxiliar contábil", "analista contábil", "analista financeiro",
    ],
    "admin_hr": [
        "asistente administrativo", "asistente administrativa", "auxiliar administrativo", "secretaria",
        "secretaria ejecutiva", "asistente de gerencia", "asistente de recursos humanos", "analista de recursos humanos",
        "reclutador", "reclutadora", "analista de selección", "analista de planillas", "analista de nómina",
        "asistente de compras", "administrative assistant", "office assistant", "executive assistant", "HR assistant",
        "recruiter", "HR analyst", "assistente administrativo", "auxiliar administrativo", "analista de RH", "recrutador",
    ],
    "education": [
        "profesor", "profesora", "docente", "profesor de inglés", "profesora de inglés", "maestra", "maestro",
        "docente de primaria", "docente de inicial", "docente universitario", "tutor", "auxiliar de educación",
        "coordinador académico", "teacher", "English teacher", "tutor online", "teaching assistant",
        "professor", "professora", "professor de inglês", "pedagoga",
    ],
    "logistics_operations": [
        "asistente de logística", "auxiliar de almacén", "almacenero", "operario de almacén", "jefe de almacén",
        "analista de logística", "conductor", "chofer", "repartidor", "motorizado", "operador de montacargas",
        "despachador", "operario de producción", "supervisor de operaciones", "asistente de comercio exterior",
        "warehouse assistant", "logistics assistant", "driver", "delivery driver", "forklift operator", "dispatcher",
        "motorista", "entregador", "auxiliar de logística", "operador de empilhadeira",
    ],
    "hospitality_retail": [
        "mesero", "mesera", "mozo", "cocinero", "cocinera", "ayudante de cocina", "barista", "bartender",
        "recepcionista de hotel", "camarera de pisos", "vendedor de tienda", "reponedor", "jefe de tienda",
        "waiter", "cook", "kitchen assistant", "store assistant", "hotel receptionist", "garçom", "cozinheiro",
        "atendente de loja",
    ],
    "engineering_construction": [
        "ingeniero civil", "ingeniera civil", "residente de obra", "supervisor de obra", "asistente de obra",
        "técnico de mantenimiento", "electricista", "técnico electricista", "soldador", "maestro de obra", "arquitecto",
        "arquitecta", "dibujante", "dibujante CAD", "ingeniero mecánico", "ingeniero electricista", "civil engineer",
        "site supervisor", "maintenance technician", "electrician", "architect", "draftsman", "engenheiro civil",
        "técnico de manutenção", "eletricista",
    ],
    "industrial": [
        "ingeniero industrial", "ingeniera industrial", "analista de procesos", "analista de mejora continua",
        "supervisor de producción", "jefe de producción", "analista de calidad", "inspector de calidad",
        "analista de planeamiento", "planner de producción", "industrial engineer", "process engineer",
        "production supervisor", "quality analyst", "continuous improvement analyst", "engenheiro de produção",
        "analista de processos", "analista de qualidade",
    ],
    "psychology": [
        "psicólogo", "psicóloga", "psicólogo clínico", "psicóloga clínica", "psicólogo organizacional",
        "psicóloga organizacional", "psicólogo educativo", "psicóloga educativa", "psicoterapeuta", "terapeuta",
        "psicólogo de selección", "practicante de psicología", "psychologist", "clinical psychologist",
        "organizational psychologist", "school psychologist", "therapist", "psicólogo escolar", "psicóloga escolar",
    ],
    "social_services": [
        "trabajador social", "trabajadora social", "asistente social", "promotor social", "promotora social",
        "gestor de casos", "coordinador de proyectos sociales", "social worker", "case manager", "community worker",
        "assistente social", "educador social",
    ],
    "agriculture": [
        "ingeniero agrónomo", "ingeniera agrónoma", "agrónomo", "técnico agropecuario", "técnico agrícola",
        "supervisor de campo", "jefe de fundo", "evaluador de campo", "médico veterinario", "veterinario",
        "veterinaria", "zootecnista", "agronomist", "field technician", "veterinarian", "farm supervisor",
        "engenheiro agrônomo", "técnico agrícola",
    ],
    "science_lab": [
        "analista de laboratorio", "asistente de laboratorio", "técnico de laboratorio", "químico", "química",
        "biólogo", "bióloga", "microbiólogo", "analista de control de calidad", "asistente de investigación",
        "laboratory analyst", "lab technician", "chemist", "biologist", "research assistant",
        "analista de laboratório", "técnico de laboratório",
    ],
    "design_creative": [
        "diseñador gráfico", "diseñadora gráfica", "diseñador UX/UI", "diseñadora UX/UI", "editor de video",
        "editora de video", "fotógrafo", "fotógrafa", "ilustrador", "creador de contenido", "redactor", "copywriter",
        "graphic designer", "UX designer", "UI designer", "video editor", "photographer", "illustrator",
        "content creator", "designer gráfico", "editor de vídeo",
    ],
    "legal": [
        "abogado", "abogada", "asistente legal", "asistente de abogado", "practicante de derecho", "analista legal",
        "analista de cumplimiento", "procurador", "lawyer", "legal assistant", "paralegal", "compliance analyst",
        "advogado", "advogada", "assistente jurídico",
    ],
}


# Words often added to a title ("psicóloga infantil", "analista junior")
EXTRA_WORDS = ["junior", "senior", "semi", "practicante", "pasante", "trainee", "jefe", "jefa", "coordinador",
               "coordinadora", "gerente", "supervisora", "especialista", "infantil", "adultos", "bilingüe",
               "remoto", "remota", "inglés", "español", "portugués", "nocturno", "turno", "tiempo", "medio",
               "completo", "hospitalaria", "hospitalario", "clínico", "comunitario", "comunitaria", "pediátrica",
               "pediátrico", "quirófano", "emergencias", "intensivos", "ventas", "costos", "planta", "campo"]


def catalog() -> list[str]:
    """Every known title once (first spelling wins)."""
    seen, out = set(), []
    for titles in TITLES.values():
        for t in titles:
            k = normalize(t)
            if k not in seen:
                seen.add(k)
                out.append(t)
    return out


def _words() -> dict[str, str]:
    """normalized word -> how it is written in the catalog (with accents)."""
    out: dict[str, str] = {}
    for t in catalog():
        for raw in t.split():
            out.setdefault(normalize(raw), raw.lower() if not raw.isupper() else raw)
    for w in EXTRA_WORDS:
        out.setdefault(normalize(w), w)
    return out


def distance(a: str, b: str) -> int:
    """Edit distance where swapping two neighbour letters counts as one typo."""
    d = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cost = a[i - 1] != b[j - 1]
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[len(a)][len(b)]


def _close(word: str, words) -> str | None:
    """Closest known word with the same first letter: 1 typo allowed, 2 from 7 letters on."""
    limit = 1 if len(word) < 7 else 2
    best, best_d = None, limit + 1
    for w in words:
        if w[:1] != word[:1] or abs(len(w) - len(word)) > limit:
            continue
        dist = distance(word, w)
        if dist < best_d:
            best, best_d = w, dist
    return best


def _split(word: str, words) -> str | None:
    """'auxiliarcontable' -> 'auxiliar contable' when both halves are known words."""
    for i in range(3, len(word) - 2):
        a, b = word[:i], word[i:]
        if a in words and b in words:
            return f"{a} {b}"
    return None


def suggest(title: str) -> str | None:
    """A corrected title when `title` looks misspelled or glued, else None.
    Returns the catalog spelling (with accents) when the fix is a known title."""
    norm = normalize(title)
    if not norm:
        return None
    by_norm = {normalize(t): t for t in catalog()}
    if norm in by_norm:
        return None
    squashed = {k.replace(" ", ""): t for k, t in by_norm.items()}
    if norm.replace(" ", "") in squashed:
        return _case(title, squashed[norm.replace(" ", "")])
    words = _words()
    raw = title.split()
    if len(raw) != len(norm.split()):
        raw = norm.split()
    fixed, changed = [], False
    for orig, w in zip(raw, norm.split()):
        if w in words or len(w) < 4 or w.isdigit():
            fixed.append(orig)
            continue
        alt = _split(w, words) or _close(w, words)
        if alt:
            fixed.append(" ".join(words.get(p, p) for p in alt.split()))
            changed = True
        else:
            fixed.append(orig)
    if not changed:
        return None
    guess = " ".join(fixed)
    return _case(title, by_norm.get(normalize(guess), guess))


def _case(typed: str, fix: str) -> str:
    """Keeps the capital letter the person typed: "Contdor" -> "Contador"."""
    return fix[:1].upper() + fix[1:] if typed.strip()[:1].isupper() else fix


def fields_for_roles(roles: list[str]) -> list[str]:
    """Career fields whose known titles match the typed roles (most matches first)."""
    hits: dict[str, int] = {}
    for r in roles:
        n = normalize(r)
        for f, titles in TITLES.items():
            if any(normalize(t) == n or normalize(t) in n or (len(n) >= 5 and n in normalize(t)) for t in titles):
                hits[f] = hits.get(f, 0) + 1
    return [f for f, _ in sorted(hits.items(), key=lambda x: -x[1])]
