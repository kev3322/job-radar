"""Career fields: job-radar is for anyone, not only programmers.

Each field brings:
  * a skill vocabulary (display name -> how it may be written in a posting, in English/Spanish/Portuguese),
    used to find what a posting asks for, to score it and to measure your CV against it;
  * example roles, used by the setup assistant (`job-radar setup`) as suggestions;
  * whether the remote tech job boards make sense for it.

Pick yours in profile.yaml: `fields: [health, customer_service]`, or `[other]` to rely only on your job titles.
Without `fields`, "tech" is assumed (the behaviour of earlier versions). The setup assistant guesses the field
from the CV and the job titles (`roles.fields_for_roles`). Add your own skills in profile.yaml with `aliases` for anything missing.
"""

from __future__ import annotations

from .scoring import MARKET_VOCAB

FIELDS: dict[str, dict] = {
    "tech": {
        "label": {"en": "Technology / software / IT", "es": "Tecnología / software / TI", "pt": "Tecnologia / software / TI"},
        "roles": ["backend developer", "frontend developer", "QA tester", "data analyst", "IT support", "cybersecurity analyst"],
        "tech_boards": True,
        "vocab": MARKET_VOCAB,
    },
    "health": {
        "label": {"en": "Health care", "es": "Salud", "pt": "Saúde"},
        "roles": ["nurse", "nursing technician", "pharmacist", "medical assistant", "physiotherapist", "dentist"],
        "vocab": {
            "Patient care": ["patient care", "atencion al paciente", "atencion de pacientes", "cuidado del paciente", "cuidado de pacientes", "atendimento ao paciente"],
            "Nursing": ["nursing", "enfermeria", "enfermagem"],
            "Triage": ["triage", "triaje", "triagem"],
            "Vital signs": ["vital signs", "signos vitales", "sinais vitais"],
            "Medication administration": ["medication administration", "administracion de medicamentos", "administracao de medicamentos"],
            "First aid": ["first aid", "primeros auxilios", "primeiros socorros"],
            "BLS / CPR": ["bls", "cpr", "rcp", "soporte vital basico", "suporte basico de vida"],
            "Biosafety": ["biosafety", "bioseguridad", "biosseguranca"],
            "Clinical records": ["medical records", "historia clinica", "historias clinicas", "prontuario"],
            "Pharmacy": ["pharmacy", "farmacia", "dispensing", "dispensacion"],
            "Laboratory": ["laboratory", "laboratorio"],
            "ICU": ["icu", "uci", "cuidados intensivos", "terapia intensiva", "uti"],
            "Emergency care": ["emergency", "emergencias", "urgencias", "pronto socorro"],
            "Health license": ["licensed", "colegiatura", "colegiado", "habilitado", "registro profissional", "coren"],
        },
    },
    "sales_marketing": {
        "label": {"en": "Sales / marketing", "es": "Ventas / marketing", "pt": "Vendas / marketing"},
        "roles": ["sales executive", "account manager", "community manager", "marketing assistant", "telemarketer", "store seller"],
        "tech_boards": True,
        "vocab": {
            "Sales": ["sales", "ventas", "vendas", "comercial"],
            "B2B sales": ["b2b"], "B2C sales": ["b2c"],
            "Prospecting": ["prospecting", "prospeccion", "prospeccao", "lead generation", "generacion de leads"],
            "Negotiation": ["negotiation", "negociacion", "negociacao"],
            "Sales targets": ["sales targets", "quota", "metas de venta", "metas comerciais", "cuota"],
            "CRM": ["crm", "salesforce", "hubspot", "pipedrive", "zoho"],
            "Digital marketing": ["digital marketing", "marketing digital"],
            "Social media": ["social media", "redes sociales", "redes sociais", "community manager"],
            "SEO / SEM": ["seo", "sem", "google ads"],
            "Meta Ads": ["meta ads", "facebook ads", "instagram ads"],
            "Content creation": ["content creation", "creacion de contenido", "criacao de conteudo", "copywriting"],
            "Google Analytics": ["google analytics", "analytics"],
            "Email marketing": ["email marketing", "mailchimp"],
            "Market research": ["market research", "investigacion de mercado", "pesquisa de mercado"],
        },
    },
    "customer_service": {
        "label": {"en": "Customer service / call center", "es": "Atención al cliente / call center", "pt": "Atendimento ao cliente / call center"},
        "roles": ["customer service representative", "call center agent", "receptionist", "customer support", "cashier"],
        "tech_boards": True,
        "vocab": {
            "Customer service": ["customer service", "atencion al cliente", "servicio al cliente", "atendimento ao cliente"],
            "Call center": ["call center", "contact center", "centro de llamadas", "teleatendimento"],
            "Customer support": ["customer support", "soporte al cliente", "suporte ao cliente", "help desk"],
            "Complaint handling": ["complaints", "reclamos", "quejas", "reclamacoes"],
            "Phone support": ["phone support", "atencion telefonica", "atendimento telefonico"],
            "Live chat": ["live chat", "chat support", "soporte por chat", "whatsapp"],
            "Zendesk": ["zendesk", "freshdesk", "intercom"],
            "Upselling": ["upselling", "cross-selling", "venta cruzada"],
            "Customer retention": ["retention", "retencion", "retencao", "fidelizacion", "fidelizacao"],
            "Cash handling": ["cash handling", "manejo de caja", "caixa", "cajero", "cajera"],
            "Rotating shifts": ["rotating shifts", "turnos rotativos", "turnos rotativos", "escala"],
        },
    },
    "finance_accounting": {
        "label": {"en": "Finance / accounting", "es": "Finanzas / contabilidad", "pt": "Finanças / contabilidade"},
        "roles": ["accountant", "accounting assistant", "financial analyst", "auditor", "treasury assistant", "billing assistant"],
        "vocab": {
            "Accounting": ["accounting", "contabilidad", "contabilidade", "contable", "contabil"],
            "Bookkeeping": ["bookkeeping", "registros contables", "teneduria"],
            "Accounts payable": ["accounts payable", "cuentas por pagar", "contas a pagar"],
            "Accounts receivable": ["accounts receivable", "cuentas por cobrar", "contas a receber", "cobranzas"],
            "Bank reconciliation": ["bank reconciliation", "conciliacion bancaria", "conciliacao bancaria", "conciliaciones"],
            "Taxes": ["tax", "taxes", "tributacion", "tributario", "impuestos", "impostos", "sunat", "afip", "arca", "dian", "sii"],
            "Payroll": ["payroll", "planillas", "nomina", "folha de pagamento"],
            "Financial statements": ["financial statements", "estados financieros", "demonstracoes financeiras"],
            "Budgeting": ["budget", "presupuesto", "orcamento"],
            "Auditing": ["audit", "auditoria"],
            "IFRS": ["ifrs", "niif", "nic"],
            "Excel": ["excel", "tablas dinamicas", "pivot tables"],
            "ERP": ["erp", "sap", "oracle", "siigo", "concar", "totvs"],
            "Treasury": ["treasury", "tesoreria", "tesouraria"],
        },
    },
    "admin_hr": {
        "label": {"en": "Administration / HR", "es": "Administración / RR. HH.", "pt": "Administração / RH"},
        "roles": ["administrative assistant", "office assistant", "HR assistant", "recruiter", "executive assistant", "secretary"],
        "tech_boards": True,
        "vocab": {
            "Office administration": ["administrative", "administrativo", "administrativa", "office management"],
            "Document management": ["document management", "gestion documental", "archivo", "gestao documental"],
            "Scheduling": ["scheduling", "agenda", "agendamiento", "calendar management"],
            "Microsoft Office": ["microsoft office", "ms office", "office 365", "powerpoint"],
            "Google Workspace": ["google workspace", "google sheets", "google docs"],
            "Data entry": ["data entry", "digitacion", "ingreso de datos", "digitacao"],
            "Recruitment": ["recruitment", "reclutamiento", "recrutamento", "seleccion de personal", "talent acquisition"],
            "Onboarding": ["onboarding", "induccion", "integracao"],
            "Payroll": ["payroll", "planillas", "nomina", "folha de pagamento"],
            "Labor law": ["labor law", "legislacion laboral", "legislacao trabalhista"],
            "Purchasing": ["purchasing", "compras", "procurement"],
            "Inventory control": ["inventory", "inventario", "estoque"],
        },
    },
    "education": {
        "label": {"en": "Education / teaching", "es": "Educación / docencia", "pt": "Educação / docência"},
        "roles": ["teacher", "English teacher", "tutor", "teaching assistant", "early childhood educator"],
        "tech_boards": True,
        "vocab": {
            "Teaching": ["teaching", "docencia", "ensenanza", "docencia universitaria", "ensino"],
            "Lesson planning": ["lesson planning", "planificacion de clases", "programacion curricular", "planejamento de aulas"],
            "Classroom management": ["classroom management", "manejo de aula", "gestao de sala"],
            "Assessment": ["assessment", "evaluacion", "avaliacao"],
            "Early childhood": ["early childhood", "educacion inicial", "educacion infantil", "educacao infantil"],
            "Primary education": ["primary", "primaria", "ensino fundamental"],
            "Secondary education": ["secondary", "secundaria", "ensino medio"],
            "Tutoring": ["tutoring", "tutoria", "reforzamiento", "aulas particulares"],
            "E-learning": ["e-learning", "online teaching", "educacion virtual", "moodle", "google classroom"],
            "ESL / English teaching": ["esl", "efl", "tefl", "celta", "english teacher", "profesor de ingles"],
            "Special education": ["special education", "educacion especial", "educacao especial", "inclusion"],
        },
    },
    "logistics_operations": {
        "label": {"en": "Logistics / warehouse / transport & delivery", "es": "Logística / almacén / transporte y reparto", "pt": "Logística / armazém / transporte e entregas"},
        "roles": ["warehouse assistant", "logistics assistant", "driver", "delivery driver", "operator", "dispatcher"],
        "vocab": {
            "Warehouse": ["warehouse", "almacen", "armazem", "deposito"],
            "Inventory control": ["inventory", "inventario", "estoque", "kardex"],
            "Picking & packing": ["picking", "packing", "despacho", "expedicao"],
            "Forklift": ["forklift", "montacargas", "empilhadeira", "autoelevador"],
            "Driver's license": ["driver's license", "drivers license", "licencia de conducir", "brevete", "cnh", "carteira de motorista"],
            "Distribution": ["distribution", "distribucion", "distribuicao", "reparto", "delivery"],
            "Route planning": ["routing", "rutas", "rotas", "ruteo"],
            "Supply chain": ["supply chain", "cadena de suministro", "cadeia de suprimentos"],
            "Import / export": ["import", "export", "comercio exterior", "aduanas", "comex"],
            "Occupational safety": ["occupational safety", "seguridad y salud en el trabajo", "sst", "hse", "seguranca do trabalho", "epp"],
            "Quality control": ["quality control", "control de calidad", "controle de qualidade"],
            "Production line": ["production", "produccion", "producao", "linea de produccion"],
        },
    },
    "hospitality_retail": {
        "label": {"en": "Hospitality / food / retail", "es": "Hotelería / gastronomía / retail", "pt": "Hotelaria / gastronomia / varejo"},
        "roles": ["waiter", "cook", "barista", "store assistant", "hotel receptionist", "kitchen assistant"],
        "vocab": {
            "Food handling": ["food handling", "manipulacion de alimentos", "manipulacao de alimentos", "carnet de sanidad"],
            "Cooking": ["cooking", "cocina", "cozinha", "chef", "cocinero", "cozinheiro"],
            "Table service": ["waiter", "waitress", "mesero", "mozo", "garcom", "atencion en mesa"],
            "Barista": ["barista", "coffee"],
            "Bartending": ["bartender", "bar"],
            "Hotel front desk": ["front desk", "recepcion", "recepcao", "check-in"],
            "Housekeeping": ["housekeeping", "limpieza", "limpeza", "camarera de pisos"],
            "Retail sales": ["retail", "tienda", "loja", "vendedor de tienda", "piso de venta"],
            "Visual merchandising": ["visual merchandising", "merchandising", "reposicion"],
            "Cash handling": ["cash handling", "manejo de caja", "caixa", "cajero", "cajera"],
            "Hygiene standards": ["haccp", "bpm", "buenas practicas de manufactura", "boas praticas"],
        },
    },
    "engineering_construction": {
        "label": {"en": "Civil engineering / construction / maintenance", "es": "Ingeniería civil / construcción / mantenimiento", "pt": "Engenharia civil / construção / manutenção"},
        "roles": ["civil engineer", "site supervisor", "maintenance technician", "electrician", "architect", "draftsman"],
        "vocab": {
            "AutoCAD": ["autocad", "cad"], "Revit": ["revit", "bim"], "Civil 3D": ["civil 3d"], "S10": ["s10"],
            "MS Project": ["ms project", "microsoft project", "primavera", "p6"],
            "Site supervision": ["site supervision", "supervision de obra", "residente de obra", "fiscalizacao de obra"],
            "Cost estimation": ["cost estimation", "metrados", "presupuestos de obra", "orcamento de obra"],
            "Preventive maintenance": ["preventive maintenance", "mantenimiento preventivo", "manutencao preventiva"],
            "Corrective maintenance": ["corrective maintenance", "mantenimiento correctivo", "manutencao corretiva"],
            "Electrical installations": ["electrical", "instalaciones electricas", "instalacoes eletricas", "electricista", "eletricista"],
            "Welding": ["welding", "soldadura", "soldagem"],
            "Lean / continuous improvement": ["lean", "kaizen", "5s", "mejora continua", "melhoria continua"],
            "Occupational safety": ["occupational safety", "seguridad y salud en el trabajo", "sst", "hse", "seguranca do trabalho"],
            "ISO 9001": ["iso 9001", "iso"],
        },
    },
    "design_creative": {
        "label": {"en": "Design / creative / media", "es": "Diseño / creatividad / medios", "pt": "Design / criação / mídia"},
        "roles": ["graphic designer", "UX/UI designer", "video editor", "photographer", "illustrator", "content creator"],
        "tech_boards": True,
        "vocab": {
            "Photoshop": ["photoshop"], "Illustrator": ["illustrator"], "InDesign": ["indesign"],
            "Figma": ["figma"], "Canva": ["canva"], "Premiere": ["premiere"], "After Effects": ["after effects"],
            "CapCut": ["capcut"], "DaVinci Resolve": ["davinci"],
            "UX/UI": ["ux", "ui", "user experience", "experiencia de usuario"],
            "Branding": ["branding", "identidad visual", "identidade visual"],
            "Video editing": ["video editing", "edicion de video", "edicao de video"],
            "Photography": ["photography", "fotografia"],
            "Portfolio": ["portfolio", "portafolio", "portfolio"],
        },
    },
    "legal": {
        "label": {"en": "Legal", "es": "Derecho / legal", "pt": "Direito / jurídico"},
        "roles": ["lawyer", "legal assistant", "paralegal", "compliance analyst"],
        "vocab": {
            "Litigation": ["litigation", "litigios", "contencioso", "litigio"],
            "Contracts": ["contracts", "contratos"],
            "Corporate law": ["corporate law", "derecho corporativo", "derecho societario", "direito societario"],
            "Labor law": ["labor law", "derecho laboral", "direito trabalhista"],
            "Tax law": ["tax law", "derecho tributario", "direito tributario"],
            "Compliance": ["compliance", "cumplimiento normativo", "conformidade"],
            "Legal research": ["legal research", "investigacion juridica", "pesquisa juridica"],
            "Bar membership": ["bar", "colegiatura", "colegiado", "oab"],
        },
    },
    "industrial": {
        "label": {"en": "Industrial engineering / production", "es": "Ingeniería industrial / producción", "pt": "Engenharia de produção / industrial"},
        "roles": ["industrial engineer", "production supervisor", "process analyst", "quality analyst", "planning analyst"],
        "vocab": {
            "Process improvement": ["process improvement", "mejora de procesos", "melhoria de processos", "reingenieria"],
            "Lean / continuous improvement": ["lean", "kaizen", "5s", "mejora continua", "melhoria continua", "lean manufacturing"],
            "Six Sigma": ["six sigma", "seis sigma", "green belt", "black belt"],
            "Production planning": ["production planning", "planeamiento de la produccion", "planificacion de la produccion", "pcp", "mrp"],
            "Quality management": ["quality management", "gestion de calidad", "gestao da qualidade", "iso 9001"],
            "KPIs": ["kpi", "kpis", "indicadores"],
            "Cost reduction": ["cost reduction", "reduccion de costos", "reducao de custos"],
            "Supply chain": ["supply chain", "cadena de suministro", "cadeia de suprimentos"],
            "Time and motion study": ["time study", "estudio de tiempos", "estudo de tempos", "tiempos y movimientos"],
            "Occupational safety": ["occupational safety", "seguridad y salud en el trabajo", "sst", "hse", "seguranca do trabalho"],
            "ERP": ["erp", "sap", "oracle", "totvs"],
            "Power BI": ["power bi", "dashboards"],
            "Excel": ["excel", "tablas dinamicas", "pivot tables"],
        },
    },
    "psychology": {
        "label": {"en": "Psychology", "es": "Psicología", "pt": "Psicologia"},
        "roles": ["psychologist", "clinical psychologist", "organizational psychologist", "school psychologist", "therapist"],
        "vocab": {
            "Psychological assessment": ["psychological assessment", "evaluacion psicologica", "avaliacao psicologica", "psicodiagnostico"],
            "Psychotherapy": ["psychotherapy", "psicoterapia", "terapia"],
            "CBT": ["cbt", "cognitive behavioral", "cognitivo conductual", "cognitivo-conductual", "tcc"],
            "Psychometric tests": ["psychometric", "psicometria", "pruebas psicometricas", "testes psicologicos"],
            "Clinical interviews": ["clinical interview", "entrevista clinica"],
            "Talent selection": ["recruitment", "seleccion de personal", "reclutamiento", "recrutamento", "assessment center"],
            "Organizational climate": ["organizational climate", "clima laboral", "clima organizacional"],
            "Training": ["training", "capacitacion", "capacitacao", "treinamento"],
            "School counseling": ["school counseling", "orientacion escolar", "psicologia educativa", "psicologia escolar"],
            "Crisis intervention": ["crisis intervention", "intervencion en crisis", "intervencao em crise"],
            "Mental health": ["mental health", "salud mental", "saude mental"],
            "Professional license": ["licensed", "colegiatura", "colegiado", "matricula", "crp"],
        },
    },
    "social_services": {
        "label": {"en": "Social work / community", "es": "Trabajo social / comunidad", "pt": "Serviço social / comunidade"},
        "roles": ["social worker", "community promoter", "case manager", "NGO project assistant"],
        "vocab": {
            "Case management": ["case management", "gestion de casos", "gestao de casos"],
            "Home visits": ["home visits", "visitas domiciliarias", "visitas domiciliares"],
            "Social programs": ["social programs", "programas sociales", "programas sociais"],
            "Community work": ["community", "comunitario", "comunitaria", "comunitario"],
            "Social diagnosis": ["social diagnosis", "diagnostico social"],
            "Project management": ["project management", "gestion de proyectos", "gestao de projetos", "marco logico"],
            "Vulnerable populations": ["vulnerable", "poblacion vulnerable", "populacao vulneravel"],
            "Child protection": ["child protection", "proteccion infantil", "protecao infantil"],
            "Report writing": ["reports", "informes sociales", "relatorios"],
        },
    },
    "agriculture": {
        "label": {"en": "Agriculture / agronomy / veterinary", "es": "Agro / agronomía / veterinaria", "pt": "Agro / agronomia / veterinária"},
        "roles": ["agronomist", "field technician", "farm supervisor", "veterinarian", "zootechnician"],
        "vocab": {
            "Crop management": ["crop management", "manejo de cultivos", "manejo de culturas", "cultivos"],
            "Irrigation": ["irrigation", "riego", "irrigacao", "riego tecnificado"],
            "Pest control": ["pest control", "control de plagas", "controle de pragas", "fitosanidad", "fitossanidade"],
            "Soil analysis": ["soil analysis", "analisis de suelos", "analise de solo"],
            "Harvest": ["harvest", "cosecha", "colheita"],
            "Agro-export": ["agroexport", "agroexportacion", "agroexportadora", "packing"],
            "GlobalG.A.P.": ["globalgap", "global gap", "bpa", "buenas practicas agricolas"],
            "Livestock": ["livestock", "ganaderia", "pecuaria", "ganado"],
            "Animal health": ["animal health", "sanidad animal", "sanidade animal", "veterinaria"],
            "Food safety": ["food safety", "inocuidad", "haccp", "seguranca alimentar"],
            "Driver's license": ["driver's license", "licencia de conducir", "brevete", "cnh"],
        },
    },
    "science_lab": {
        "label": {"en": "Science / laboratory", "es": "Ciencias / laboratorio", "pt": "Ciências / laboratório"},
        "roles": ["laboratory analyst", "chemist", "biologist", "quality control analyst", "research assistant"],
        "vocab": {
            "Laboratory": ["laboratory", "laboratorio"],
            "Chemical analysis": ["chemical analysis", "analisis quimico", "analise quimica", "titulacion"],
            "Microbiology": ["microbiology", "microbiologia"],
            "Chromatography": ["chromatography", "cromatografia", "hplc", "gc-ms"],
            "Spectrophotometry": ["spectrophotometry", "espectrofotometria", "uv-vis"],
            "GLP": ["glp", "good laboratory practices", "buenas practicas de laboratorio", "bpl"],
            "ISO 17025": ["iso 17025", "17025"],
            "Quality control": ["quality control", "control de calidad", "controle de qualidade"],
            "Sampling": ["sampling", "muestreo", "amostragem"],
            "Research": ["research", "investigacion", "pesquisa"],
            "Data analysis": ["data analysis", "analisis de datos", "analise de dados", "estadistica", "spss"],
        },
    },
    "other": {
        "label": {"en": "Other (I'll just type my job titles)", "es": "Otra (solo escribo mis puestos)", "pt": "Outra (só escrevo meus cargos)"},
        "roles": [],
        "tech_boards": True,
        "vocab": {},
    },
}

# Skills that are useful in almost every job
GENERAL_VOCAB: dict[str, list[str]] = {
    "Excel": ["excel"],
    "Microsoft Office": ["microsoft office", "ms office", "office 365"],
    "English": ["english", "ingles", "ingles avanzado", "ingles intermedio"],
    "Portuguese": ["portuguese", "portugues"],
    "Driver's license": ["driver's license", "drivers license", "licencia de conducir", "brevete", "cnh"],
    "Customer service": ["customer service", "atencion al cliente", "servicio al cliente", "atendimento ao cliente"],
    "Teamwork": ["teamwork", "trabajo en equipo", "trabalho em equipe"],
    "Availability for shifts": ["shifts", "turnos", "disponibilidad horaria", "disponibilidade de horario"],
}


def vocab_for(fields: list[str] | None) -> dict[str, list[str]]:
    """Vocabulary for the chosen fields (default: tech), plus skills common to every job."""
    chosen = [f for f in (fields or ["tech"]) if f in FIELDS] or ["tech"]
    out: dict[str, list[str]] = {}
    for f in chosen:
        out.update(FIELDS[f]["vocab"])
    if chosen != ["tech"]:
        out.update({k: v for k, v in GENERAL_VOCAB.items() if k not in out})
    return out


def uses_tech_boards(fields: list[str] | None) -> bool:
    return any(FIELDS.get(f, {}).get("tech_boards") for f in (fields or ["tech"]))


def guess_fields(text_norm: str, top: int = 2, fallback: list[str] | None = None) -> list[str]:
    """Most likely fields for a CV (already normalized), by how many of each field's skills it mentions."""
    from .text import contains_term
    hits = {f: sum(any(contains_term(text_norm, a) for a in aliases) for aliases in d["vocab"].values())
            for f, d in FIELDS.items()}
    ranked = [f for f, n in sorted(hits.items(), key=lambda x: -x[1]) if n >= 2]
    return ranked[:top] or (["tech"] if fallback is None else fallback)


# We Work Remotely RSS categories per field (used when config.yaml does not list any)
WWR_CATEGORIES = {
    "tech": ["remote-back-end-programming-jobs", "remote-full-stack-programming-jobs", "remote-front-end-programming-jobs",
             "remote-devops-sysadmin-jobs"],
    "customer_service": ["remote-customer-support-jobs"],
    "sales_marketing": ["remote-sales-and-marketing-jobs"],
    "design_creative": ["remote-design-jobs"],
    "admin_hr": ["remote-management-and-finance-jobs"],
    "finance_accounting": ["remote-management-and-finance-jobs"],
}
