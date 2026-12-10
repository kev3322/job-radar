"""Local assistant server: token required, localhost only, answers validated, finish writes the files."""
import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

import pytest
import yaml

from job_radar import webapp


@pytest.fixture()
def server(tmp_path):
    st = webapp.State(tmp_path, False, "es")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), webapp.make_handler(st))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield st, f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def post(url, path, body, token):
    req = urllib.request.Request(url + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"X-Token": token, "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def test_token_required(server):
    st, url = server
    with pytest.raises(urllib.error.HTTPError) as e:
        post(url, "/api/boot", {}, "wrong")
    assert e.value.code == 403
    with pytest.raises(urllib.error.HTTPError):
        urllib.request.urlopen(url + "/?t=wrong")
    assert urllib.request.urlopen(f"{url}/?t={st.token}").status == 200
    boot = post(url, "/api/boot", {}, st.token)
    assert "pe" in boot["countries"] and any(f["id"] == "health" for f in boot["fields"])


def test_finish_writes_validated_config(server, tmp_path):
    st, url = server
    body = {"lang": "es", "fields": ["finance_accounting", "evil"], "roles": ["Contador"], "level": "9",
            "languages": {"es": "native"}, "country": "Chile", "modes": ["remote", "space"], "min_salary": "-5",
            "prio_countries": ["United States", "latam"], "prio_languages": ["es"], "usd": True,
            "pdf_folder": str(tmp_path / "PDFs"), "at": ["7:00", "18:30"], "notify": False}
    post(url, "/api/finish", body, st.token)
    cfg = yaml.safe_load((tmp_path / "config.yaml").read_text())
    prof = yaml.safe_load((tmp_path / "profile.yaml").read_text())
    assert prof["fields"] == ["finance_accounting"] and cfg["filters"]["modalities"] == ["remote"]
    assert cfg["filters"]["min_salary_usd_month"] == 0 and cfg["schedule"] == {"at": ["07:00", "18:30"]}
    assert cfg["priorities"]["countries"] == ["United States", "latam"] and cfg["notify"] is False
