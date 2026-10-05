"""Step 10 - Query the UNHCR Microdata Library (NADA) catalogue API for Somalia.

Purpose
-------
Check whether the UNHCR Microdata Library holds displacement-flow data (e.g.
PRMN) or other microdata useful as covariates. The library runs NADA, which
exposes a public JSON API:
    https://microdata.unhcr.org/index.php/api/catalog/search?country=SOM&ps=300
(the web-UI filter `country[]=198` is an internal id and does NOT work in the API).

Output
------
outputs/exploration/10_unhcr_microdata_somalia.csv  (id, idno, title, years, access type, url)

Run
---
python scripts/exploration/10_unhcr_microdata_catalog.py   (needs internet)
"""
from __future__ import annotations

import json
import urllib.request
from datetime import date

import pandas as pd

from _common import OUT

API = "https://microdata.unhcr.org/index.php/api/catalog/search?country=SOM&ps=300"


def main() -> None:
    # A browser-like User-Agent is required by some UN web servers.
    req = urllib.request.Request(API, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        rows = json.load(r)["result"]["rows"]
    df = pd.DataFrame(rows)[["id", "idno", "title", "year_start", "year_end",
                             "form_model", "nation", "url"]]
    df = df.rename(columns={"form_model": "access_type"})   # licensed / remote / public ...
    df["queried_on"] = date.today().isoformat()
    df.to_csv(OUT / "10_unhcr_microdata_somalia.csv", index=False)
    print(df.drop(columns=["url", "queried_on"]).to_string(index=False))
    print(f"\n{len(df)} studies; any PRMN? ->",
          df["title"].str.contains("PRMN|Protection and Return|displacement monitoring", case=False).any())


if __name__ == "__main__":
    main()
