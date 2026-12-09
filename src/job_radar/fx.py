"""Exchange rates to USD, so `min_salary_usd_month` compares salaries in any currency fairly.

Live rates come from the free, keyless open.er-api.com (ExchangeRate-API, updated daily). If it cannot be
reached, the `fx_to_usd` values in config.yaml are used. Set `fx_live: false` to use only your values.
Rates by ExchangeRate-API: https://www.exchangerate-api.com
"""

from __future__ import annotations

import logging

import requests

URL = "https://open.er-api.com/v6/latest/USD"
log = logging.getLogger(__name__)


def live_to_usd(timeout: float = 15) -> dict[str, float]:
    """{"PEN": 0.288, "EUR": 1.087, ...}: how many USD one unit of each currency is worth."""
    r = requests.get(URL, timeout=timeout, headers={"User-Agent": "job-radar"})
    r.raise_for_status()
    data = r.json()
    if data.get("result") != "success":
        raise ValueError(f"exchange rate API: {data.get('result')}")
    return {cur.upper(): 1 / rate for cur, rate in (data.get("rates") or {}).items() if rate}


def resolve(cfg: dict) -> dict[str, float]:
    """Live rates (when allowed and reachable), with your config values filling any gap."""
    manual = {k.upper(): float(v) for k, v in (cfg.get("fx_to_usd") or {}).items()}
    if cfg.get("fx_live", True) is False:
        return manual
    try:
        return {**manual, **live_to_usd()}
    except (requests.RequestException, ValueError) as e:
        log.warning("live exchange rates unavailable (%s); using fx_to_usd from config", e)
        return manual
