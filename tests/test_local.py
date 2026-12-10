"""Local mode: .env, 'is it time?' (every N hours or fixed times), scheduler command."""
from datetime import datetime
from pathlib import Path

import pytest

from job_radar import local


def ts(*a):
    return datetime(*a).timestamp()


def test_env_roundtrip(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    local.save_env({"A": "1", "B": "x y"}, env)
    local.save_env({"A": "2"}, env)
    monkeypatch.delenv("A", raising=False)
    monkeypatch.delenv("B", raising=False)
    local.load_env(env)
    import os
    assert os.environ["A"] == "2" and os.environ["B"] == "x y"


def test_due_every(tmp_path):
    stamp = tmp_path / "last_run"
    assert local.due(10, stamp)  # never ran
    local.mark_run(stamp, now=ts(2026, 12, 10, 8, 0))
    assert not local.due(10, stamp, now=ts(2026, 12, 10, 17, 0))
    assert local.due(10, stamp, now=ts(2026, 12, 10, 17, 55))  # 10 min margin


def test_due_at_fixed_times(tmp_path):
    stamp = tmp_path / "last_run"
    times = local.parse_times("8, 18:30")
    assert times == ["08:00", "18:30"]
    local.mark_run(stamp, now=ts(2026, 12, 10, 8, 5))
    assert not local.due_at(times, stamp, now=ts(2026, 12, 10, 12, 0))
    assert local.due_at(times, stamp, now=ts(2026, 12, 10, 18, 40))
    # computer was off from 18:00 to next morning 07:00: catches up on wake
    assert local.due_at(times, stamp, now=ts(2026, 12, 11, 7, 0))


def test_parse_times_rejects_bad():
    with pytest.raises(ValueError):
        local.parse_times("25:00")


def test_command_and_dry_schedule(tmp_path):
    cmd = local.command(tmp_path, at=["08:00", "18:00"])
    assert cmd[1:3] == ["-m", "job_radar"] and "--at" in cmd and "08:00,18:00" in cmd
    assert "--every" in local.command(tmp_path, every=6)
