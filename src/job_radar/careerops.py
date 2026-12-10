"""Optional: what career-ops is, how popular it is (live GitHub stars) and how to install it.

career-ops (by @santifer, MIT, https://github.com/career-ops-hq/career-ops) is an AI assistant that runs
inside an AI coding app (Claude Code, Codex...). It helps you write or improve your CV, evaluates jobs
and tailors your CV for each one. job-radar only shows this screen: it never installs anything by itself.
"""

from __future__ import annotations

import json
import urllib.request

REPO = "career-ops-hq/career-ops"
URL = f"https://github.com/{REPO}"
NODE_URL = "https://nodejs.org"

COMMANDS = [
    "npx @santifer/career-ops init",
    "cd career-ops",
    "claude",
]

T = {
    "es": {
        "title": "career-ops (opcional)", "copy": "Copiar comandos",
        "what": "Un asistente con IA, hecho por @santifer, que te ayuda a:\n"
                "  - crear o mejorar tu CV (cv.md) conversando, sin editar nada a mano\n"
                "  - evaluar una oferta: qué tanto encajas, qué te falta, sueldo esperado\n"
                "  - adaptar tu CV a cada oferta y exportarlo en PDF\n"
                "Luego job-radar usa ese CV mejorado para calcular tu % en cada oferta.",
        "stars": "Estrellas (me gusta) en GitHub: {n}", "stars_na": "Estrellas en GitHub: mira la página",
        "needs": "Necesitas: Node.js ({node}) y una app de IA en la terminal, como Claude Code (de pago) o Codex.",
        "how": "Cómo instalarlo (copia y pega en una terminal, una línea a la vez):",
        "after": "La primera vez te pregunta por tu CV y tu perfil conversando. Más info: {url}",
    },
    "en": {
        "title": "career-ops (optional)", "copy": "Copy commands",
        "what": "An AI assistant, made by @santifer, that helps you:\n"
                "  - create or improve your CV (cv.md) by chatting, nothing to edit by hand\n"
                "  - evaluate a job: how well you fit, what you lack, expected pay\n"
                "  - tailor your CV to each job and export it as PDF\n"
                "Then job-radar uses that better CV to compute your % for every job.",
        "stars": "GitHub stars (likes): {n}", "stars_na": "GitHub stars: see the page",
        "needs": "You need: Node.js ({node}) and an AI app for the terminal, such as Claude Code (paid) or Codex.",
        "how": "How to install it (copy and paste in a terminal, one line at a time):",
        "after": "The first time it asks about your CV and profile by chatting. More: {url}",
    },
    "pt": {
        "title": "career-ops (opcional)", "copy": "Copiar comandos",
        "what": "Um assistente com IA, feito por @santifer, que ajuda você a:\n"
                "  - criar ou melhorar seu currículo (cv.md) conversando, sem editar nada à mão\n"
                "  - avaliar uma vaga: quanto você combina, o que falta, salário esperado\n"
                "  - adaptar o currículo a cada vaga e exportar em PDF\n"
                "Depois o job-radar usa esse currículo melhorado para calcular seu % em cada vaga.",
        "stars": "Estrelas (curtidas) no GitHub: {n}", "stars_na": "Estrelas no GitHub: veja a página",
        "needs": "Você precisa: Node.js ({node}) e um app de IA no terminal, como Claude Code (pago) ou Codex.",
        "how": "Como instalar (copie e cole num terminal, uma linha por vez):",
        "after": "Na primeira vez ele pergunta sobre seu currículo e perfil conversando. Mais: {url}",
    },
}


def stars(timeout: float = 4) -> int | None:
    """Live star count from the public GitHub API, or None when offline or rate-limited."""
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "job-radar"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return int(json.load(r)["stargazers_count"])
    except Exception:
        return None


def parts(lang: str, n: int | None = None) -> dict:
    t = T.get(lang, T["en"])
    return {"title": t["title"], "copy": t["copy"], "what": t["what"],
            "stars": t["stars"].format(n=f"{n:,}") if n is not None else t["stars_na"],
            "needs": t["needs"].format(node=NODE_URL), "how": t["how"], "commands": COMMANDS,
            "after": t["after"].format(url=URL), "url": URL}


def text(lang: str, n: int | None = -1) -> str:
    p = parts(lang, stars() if n == -1 else n)
    cmds = "\n".join(f"    {c}" for c in p["commands"])
    return f"== {p['title']} ==\n{p['what']}\n\n{p['stars']}\n{p['needs']}\n\n{p['how']}\n{cmds}\n\n{p['after']}"
