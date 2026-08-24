#!/usr/bin/env python3

import csv
import datetime as dt
import json
import sys
import time
from pathlib import Path
 
import requests

WB_API = "https://api.worldbank.org/v2"

INDICATPRS_WB: dict[str: str] = {
    'violence_edp': '/country/all/indicator/VC.IHR.PSRC.P5',
    'women_wf_edp': '/country/all/indicator/SL.TLF.CACT.FE.NE.ZS',
    'gini_edp': '/country/all/indicator/SI.POV.GINI',
    'gdp_edp': '/country/all/indicator/NY.GDP.MKTP.CD',
    'fertility_edp': '/country/all/indicator/SP.DYN.TFRT.IN',
    'r&d_edp': '/country/all/indicator/GB.XPD.RSDV.GD.ZS'
}

PER_PAGE = 20000 
TIMEOUT = 60
RETRIES = 3
FORMAT = "?format=json&per_page=20000"

## Paths
ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
SOURCES_MD = ROOT / "data" / "SOURCES.md"
SOURCES_JSON = ROOT / "data" / "sources.json"

def _get(url: str, params: dict) -> list:

    last_err = None

    for attempt in range(1, RETRIES +1):
        try: 
            r = requests.get(url, params=params, timeout=TIMEOUT)
            r.raise_for_status()
            payload = r.json()
            if not isinstance(payload, list) or len(payload) < 2:
                raise ValueError(f"Unexpected API response shape: {str(payload)[:200]!r}")
            return payload
        except Exception as e:
            last_err = e
            wait = 2 ** attempt
            print(f"  ! attempt {attempt} failed ({e}); retrying in {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError(f"Failed to fetch {url} after {RETRIES} attempts: {last_err}")

def _paginate(url: str, params: dict) -> list[dict]:
    params = dict(params, page=1)
    payload = _get(url, params)
    total_pages = int(payload[0].get("pages", 1))
    rows = payload[1] or []
    for page in range(2, total_pages + 1):
        params["page"] = page
        payload = _get(url, params)
        rows.extend(payload[1] or [])
    return rows

def fetch_indicator(code: str) -> tuple[list[dict], str]:
    url = f"{WB_API}/country/all/indicator/{code}"
    rows = _paginate(url, {"format": "json", "per_page": PER_PAGE})
    return rows, f"{url}{FORMAT}{PER_PAGE}"
 
# FACTS
def flatten_facts(rows: list[dict]) -> list[dict]:
    out = []
    for rec in rows:
        ind = rec.get("indicator") or {}
        cty = rec.get("country") or {}
        out.append({
            "indicator_code": ind.get("id"),
            "indicator_name": ind.get("value"),
            "economy_iso3":   rec.get("countryiso3code"),
            "economy_id":     cty.get("id"), 
            "economy_name":   cty.get("value"),
            "year":           rec.get("date"),
            "value":          rec.get("value"),
        })
    return out

FACT_FIELDS = ["indicator_code", 
               "indicator_name", 
               "economy_iso3",
               "economy_id", 
               "economy_name", 
               "year", 
               "value"]

# DIMS

def flatten_countries(rows: list[dict]) -> list[dict]:
    out = []
    for rec in rows:
        region = rec.get("region") or {}
        income = rec.get("incomeLevel") or {}
        lending = rec.get("lendingType") or {}
        out.append({
            "economy_iso3":     rec.get("id"),
            "iso2code":         rec.get("iso2Code"),
            "economy_name":     rec.get("name"),
            "region_id":        region.get("id"),
            "region_value":     region.get("value"),
            "income_level_id":  income.get("id"),
            "income_level":     income.get("value"),
            "lending_type":     lending.get("value"),
            "capital_city":     rec.get("capitalCity"),
            "longitude":        rec.get("longitude"),
            "latitude":         rec.get("latitude"),
        })
    return out
 
 
DIM_FIELDS = ["economy_iso3", 
              "iso2code",
              "economy_name",
              "region_id",
              "region_value",
              "income_level_id",
              "income_level",
              "lending_type",
              "capital_city",
              "longitude",
              "latitude"]


