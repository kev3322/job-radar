"""The setup assistant as a local web page: `job-radar setup` opens it in your browser.

A tiny server on 127.0.0.1 (this computer only, random port) serves webui/ and a small JSON API that
calls wizard.py. Every API call must carry the secret token that is in the page's address, so another
website open in the browser cannot talk to it. The server stops when you close the assistant.
"""

from __future__ import annotations

import json
import secrets
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import careerops, geo, local, wizard
from .fields import FIELDS
from .roles import EXTRA_WORDS, TITLES

UI = Path(__file__).with_name("webui")
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".svg": "image/svg+xml"}
MAX_CV = 10 * 1024 * 1024


class State:
    def __init__(self, home: Path, schedule: bool, lang: str | None):
        self.home, self.schedule, self.lang = home, schedule, lang
        self.token = secrets.token_urlsafe(24)
        self.run: dict = {"state": "idle"}
        self.done = threading.Event()


def boot(st: State) -> dict:
    lang = st.lang or "es"
    return {
        "lang": lang,
        "defaults": {k: v for k, v in wizard.defaults(lang).items()},
        "fields": [{"id": k, "label": {l: FIELDS[k]["label"].get(l, k) for l in ("es", "en")},
                    "examples": {"es": TITLES.get(k, [])[:3], "en": FIELDS[k]["roles"][:3]}} for k in FIELDS],
        "titles": TITLES, "extraWords": EXTRA_WORDS,
        "countries": sorted(geo._table()),
        "home": str(st.home),
        "folders": {l: wizard.default_folder(l) for l in ("es", "en")},
    }


def pick_folder(start: str) -> str | None:
    """Native folder dialog (tkinter) when the computer has it; the page also accepts a typed path."""
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        path = filedialog.askdirectory(initialdir=start if Path(start).expanduser().is_dir() else str(Path.home()),
                                       mustexist=False)
        root.destroy()
        return path or None
    except Exception:
        return None


def answers(data: dict, st: State) -> dict:
    """Page answers -> wizard answers (validated: unknown values are dropped, numbers clamped)."""
    a = wizard.defaults(data.get("lang") if data.get("lang") in wizard.T else "en")
    a["lang"] = data.get("lang") if data.get("lang") in ("es", "en", "pt") else "en"
    a["fields"] = [f for f in data.get("fields") or [] if f in FIELDS]  # empty = guess it (wizard.resolve_fields)
    a["roles"] = [str(r).strip()[:80] for r in data.get("roles") or [] if str(r).strip()][:15]
    a["skills"] = [str(s).strip()[:60] for s in data.get("skills") or [] if str(s).strip()][:60]
    a["level"] = str(data.get("level")) if str(data.get("level")) in ("1", "2", "3", "4") else "2"
    a["languages"] = {str(k)[:2].lower(): str(v)[:8] for k, v in (data.get("languages") or {}).items()} or a["languages"]
    a["country"] = str(data.get("country") or "")[:60]
    a["city"] = str(data.get("city") or "")[:60]
    a["modes"] = [m for m in data.get("modes") or [] if m in wizard.MODES] or ["remote"]
    a["min_salary"] = max(0, min(int(data.get("min_salary") or 0), 100000))
    a["include_without_salary"] = bool(data.get("include_without_salary", True))
    a["prio_countries"] = [str(c)[:40] for c in data.get("prio_countries") or []][:20]
    a["prio_languages"] = [str(c)[:2].lower() for c in data.get("prio_languages") or []][:6]
    a["usd"] = bool(data.get("usd", True))
    a["pdf_folder"] = str(data.get("pdf_folder") or wizard.default_folder(a["lang"]))
    if data.get("at"):
        a["at"], a["every"] = local.parse_times(",".join(data["at"])), None
    else:
        a["every"], a["at"] = max(1.0, min(float(data.get("every") or 10), 168.0)), None
    a["notify"] = bool(data.get("notify", True))
    cv = data.get("cv_file")
    a["cv_file"] = cv if cv and Path(cv).is_file() else None
    return a


def make_handler(st: State):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # quiet
            pass

        def _send(self, code: int, body: bytes, ctype: str = "application/json; charset=utf-8") -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if ctype.startswith("text/html"):
                self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
                                 "script-src 'self'; connect-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200) -> None:
            self._send(code, json.dumps(obj, ensure_ascii=False).encode())

        def _ok_host(self) -> bool:  # blocks DNS-rebinding tricks
            host = (self.headers.get("Host") or "").split(":")[0]
            return host in ("127.0.0.1", "localhost")

        def do_GET(self):
            if not self._ok_host():
                return self._send(403, b"{}")
            url = urlparse(self.path)
            if url.path == "/":
                if parse_qs(url.query).get("t", [""])[0] != st.token:
                    return self._send(403, b"Open the link that job-radar printed.", "text/plain; charset=utf-8")
                return self._send(200, (UI / "index.html").read_bytes(), TYPES[".html"])
            name = url.path.lstrip("/")
            f = (UI / name).resolve()
            if f.parent == UI.resolve() and f.suffix in TYPES and f.is_file():
                return self._send(200, f.read_bytes(), TYPES[f.suffix])
            self._send(404, b"{}")

        def do_POST(self):
            if not self._ok_host() or self.headers.get("X-Token") != st.token:
                return self._send(403, b"{}")
            path = urlparse(self.path).path
            size = int(self.headers.get("Content-Length") or 0)
            if size > MAX_CV + 1024:
                return self._json({"error": "too big"}, 413)
            raw = self.rfile.read(size) if size else b""
            try:
                if path == "/api/cv":
                    return self._json(self.cv(raw))
                data = json.loads(raw or b"{}")
                if path == "/api/boot":
                    return self._json(boot(st))
                if path == "/api/folder":
                    return self._json({"path": pick_folder(str(data.get("start") or ""))})
                if path == "/api/finish":
                    out = wizard.finish(answers(data, st), st.home, st.schedule)
                    return self._json(out)
                if path == "/api/run":
                    return self._json(self.start_run())
                if path == "/api/status":
                    return self._json(st.run)
                if path == "/api/open":
                    target = st.run.get("pdf") if data.get("what") == "pdf" else str(Path(answers(data, st)["pdf_folder"]).expanduser())
                    if target:
                        Path(target).parent.mkdir(parents=True, exist_ok=True) if data.get("what") == "pdf" else Path(target).mkdir(parents=True, exist_ok=True)
                        wizard.open_path(target)
                    return self._json({"ok": bool(target)})
                if path == "/api/stars":
                    return self._json({"stars": careerops.stars()})
                if path == "/api/link":
                    if data.get("to") in (careerops.URL, careerops.NODE_URL):
                        webbrowser.open(data["to"])
                    return self._json({"ok": True})
                if path == "/api/quit":
                    st.done.set()
                    return self._json({"ok": True})
            except ValueError as e:
                return self._json({"error": str(e)}, 400)
            except Exception as e:  # shown in the page, never a crash
                return self._json({"error": f"{type(e).__name__}: {e}"}, 500)
            self._send(404, b"{}")

        def cv(self, raw: bytes) -> dict:
            name = Path(self.headers.get("X-Filename") or "cv.txt").name
            suffix = Path(name).suffix.lower()
            if suffix not in (".pdf", ".docx", ".txt", ".md", ".tex", ".png", ".jpg", ".jpeg"):
                raise ValueError(suffix or "file type")
            if not raw or len(raw) > MAX_CV:
                raise ValueError("size")
            tmp = Path(tempfile.mkdtemp(prefix="job-radar-cv-")) / f"cv{suffix}"
            tmp.write_bytes(raw)
            fields, skills = wizard.read_cv(str(tmp))
            return {"path": str(tmp), "name": name, "fields": fields, "skills": skills}

        def start_run(self) -> dict:
            if st.run.get("state") == "running":
                return st.run
            st.run = {"state": "running"}

            def work():
                try:
                    code, pdf = wizard.run_now(st.home)
                    st.run = {"state": "done", "code": code, "pdf": str(pdf) if pdf else None}
                    if pdf:
                        wizard.open_path(pdf)
                except Exception as e:
                    st.run = {"state": "error", "error": str(e)}
            threading.Thread(target=work, daemon=True).start()
            return st.run
    return Handler


def run(home: Path, lang: str | None = None, schedule: bool = True, open_browser: bool = True,
        port: int = 0) -> int:
    st = State(home, schedule, lang)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(st))
    url = f"http://127.0.0.1:{server.server_address[1]}/?t={st.token}"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"job-radar: {url}")
    if open_browser:
        webbrowser.open(url)
    try:
        st.done.wait()
    except KeyboardInterrupt:
        pass
    server.shutdown()
    return 0
