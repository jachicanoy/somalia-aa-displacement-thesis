"""P1 - reproducible literature search through the OpenAlex API (open, no key).

Purpose: check the novelty claim of article P1 (no published quantitative comparison of
displacement-measurement instruments for Somalia) with a documented, re-runnable search.
OpenAlex is NOT a substitute for Scopus / Web of Science: results are a first screen.

Each query uses the `title_and_abstract.search` filter (boolean AND/OR, quoted phrases),
publications from 2010 onwards. All records are saved with the query that found them;
duplicates across queries are merged.

Outputs
  outputs/p1/literature/openalex_search_log.csv    query, run date, n results
  outputs/p1/literature/openalex_records.csv       deduplicated records (+ abstract)

Run: python scripts/analysis/p1_literature_openalex.py   (needs internet)
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p1" / "literature"
OUT.mkdir(parents=True, exist_ok=True)

QUERIES = {
    "Q1_somalia_displacement_data": '("internal displacement" OR "internally displaced" OR IDP) AND Somalia AND (data OR monitoring OR measurement)',
    "Q2_instrument_names": '"Displacement Tracking Matrix" OR "Protection and Return Monitoring Network" OR PRMN',
    "Q3_comparison_quality": '("internal displacement" OR "internally displaced" OR "forced displacement" OR "displacement data") AND (discrepancy OR discrepancies OR concordance OR "data quality" OR "measurement error" OR undercount OR "data gaps" OR triangulation)',
    "Q4_prediction_somalia": '(forecast OR forecasting OR prediction OR predictive OR "machine learning") AND (displacement OR displaced) AND Somalia',
    "Q5_displacement_forecasting_general": '(forecasting OR prediction OR predicting OR "early warning") AND ("internally displaced" OR "internal displacement" OR "forced displacement" OR "forced migration")',
}
BASE = "https://api.openalex.org/works"
FIELDS = "id,doi,title,publication_year,primary_location,cited_by_count,type,abstract_inverted_index"


def abstract(inv: dict | None) -> str:
    """OpenAlex stores abstracts as an inverted index; rebuild the text."""
    if not inv:
        return ""
    pos = {i: w for w, idxs in inv.items() for i in idxs}
    return " ".join(pos[i] for i in sorted(pos))


def run(q: str, max_records: int = 1500) -> list[dict]:
    rows, cursor = [], "*"
    while cursor and len(rows) < max_records:
        params = {"filter": f"title_and_abstract.search:{q},from_publication_date:2010-01-01",
                  "per-page": 200, "cursor": cursor, "select": FIELDS}
        url = BASE + "?" + urllib.parse.urlencode(params)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "thesis-lit-search"}), timeout=60) as r:
            js = json.load(r)
        for w in js["results"]:
            src = ((w.get("primary_location") or {}).get("source") or {})
            rows.append({"openalex_id": w["id"], "doi": w.get("doi"), "title": w.get("title"),
                         "year": w.get("publication_year"), "venue": src.get("display_name"),
                         "type": w.get("type"), "cited_by": w.get("cited_by_count"),
                         "abstract": abstract(w.get("abstract_inverted_index")),
                         "total_hits": js["meta"]["count"]})
        cursor = js["meta"].get("next_cursor")
        time.sleep(0.3)
    return rows


def main() -> None:
    log, recs = [], []
    for name, q in QUERIES.items():
        rows = run(q)
        hits = rows[0]["total_hits"] if rows else 0
        log.append({"query_id": name, "query": q, "run_date": date.today().isoformat(),
                    "total_hits": hits, "retrieved": len(rows)})
        recs += [dict(r, query_id=name) for r in rows]
        print(f"{name}: {hits} hits, {len(rows)} retrieved")
    pd.DataFrame(log).to_csv(OUT / "openalex_search_log.csv", index=False)
    df = pd.DataFrame(recs)
    agg = (df.groupby("openalex_id")
             .agg({"doi": "first", "title": "first", "year": "first", "venue": "first", "type": "first",
                   "cited_by": "first", "abstract": "first", "query_id": lambda s: ";".join(sorted(set(s)))})
             .reset_index().sort_values("cited_by", ascending=False))
    agg.to_csv(OUT / "openalex_records.csv", index=False)
    print(f"{len(agg)} unique records")


if __name__ == "__main__":
    main()
