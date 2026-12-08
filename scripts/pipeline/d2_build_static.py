"""D2 - Static district covariates: WorldPop 2017 population and FEWS NET livelihood zones (SO_LHZ_2015).

Output: data/interim/predictors/static_district.csv (one row per PRMN district key).
Run:    python scripts/pipeline/d2_build_static.py
"""
from __future__ import annotations  # modern type hints on Python 3.10

import sys  # import path handling
from pathlib import Path  # file paths

import geopandas as gpd  # district layer

ROOT = Path(__file__).resolve().parents[2]  # repository root
sys.path.insert(0, str(ROOT / "src"))  # import somdisp without installing it

from somdisp.config import INTERIM, RAW  # noqa: E402  folders
from somdisp.static import livelihood_by_district, load_livelihood_zones, population_by_district  # noqa: E402


def main() -> None:  # build and write
    layer = gpd.read_file(INTERIM / "predictors" / "district_geometry.gpkg")  # 76 districts
    pop = population_by_district(RAW / "WORLDPOP" / "som_ppp_2017_1km_Aggregated_UNadj.tif", layer)  # population
    lhz = livelihood_by_district(layer, load_livelihood_zones(RAW / "FEWSNET" / "fdw_livelihood_zones_SO.geojson"))
    out = pop.merge(lhz.drop(columns="source"), on="district", how="left")  # one table
    assert len(out) == 76 and out["district"].is_unique, "expected the 76 PRMN districts"  # integrity
    out.to_csv(INTERIM / "predictors" / "static_district.csv", index=False)  # write
    print(f"total population 2017: {out.loc[out['source'] == 'own', 'pop_2017'].sum():,.0f}")  # sanity check
    print(out["lhz_dominant_system"].value_counts().to_string())  # districts by dominant system
    print(out.nlargest(5, "pop_2017")[["district", "pop_2017", "lhz_dominant_name"]].to_string(index=False))


if __name__ == "__main__":  # run as a script
    main()  # go
