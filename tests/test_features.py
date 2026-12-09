"""D3 design matrix: SPI sanity, agreement with the frozen baselines, and truncation invariance (no leakage)."""
import importlib.util  # load the frozen baselines script as a module
import sys  # module registry
from pathlib import Path  # file paths

import numpy as np  # numerical checks
import pandas as pd  # tables
import pytest  # skipping when data is absent

from somdisp.config import ROOT
from somdisp.features import build_design_matrix, check_no_leakage, spi

RAWDATA = (ROOT / "data" / "interim" / "predictors" / "era5land_district_month.csv").exists()  # real data present?
needs_data = pytest.mark.skipif(not RAWDATA, reason="predictor tables not available")  # skip in CI


def test_spi_is_standard_normal_in_its_own_climatology():  # sanity of the gamma transform
    rng = np.random.default_rng(1)  # fixed seed
    idx = pd.period_range("1981-01", "2017-12", freq="M")  # climatology only
    w = pd.DataFrame({"a": rng.gamma(2.0, 30.0, len(idx))}, index=idx)  # synthetic rainfall
    s = spi(w, 3, (1981, 2017))["a"].dropna()  # SPI-3
    assert abs(s.mean()) < 0.1 and abs(s.std() - 1) < 0.1  # approximately N(0, 1)


@pytest.fixture(scope="module")  # load the D3 inputs once
def inputs():
    if not RAWDATA:  # raw tables absent
        pytest.skip("predictor tables not available")
    spec = importlib.util.spec_from_file_location("d3", ROOT / "scripts" / "pipeline" / "d3_build_design_matrix.py")
    mod = importlib.util.module_from_spec(spec)  # build module object
    spec.loader.exec_module(mod)  # execute the script's definitions (main is not run)
    return mod.load_inputs()  # every predictor table


@needs_data
def test_outcome_features_match_frozen_baselines(inputs):  # same B3 structure as the frozen references
    spec = importlib.util.spec_from_file_location("baselines_v1", ROOT / "scripts" / "analysis" / "baselines_v1.py")
    b = importlib.util.module_from_spec(spec)  # the October baselines script
    sys.modules["baselines_v1"] = b  # register
    sys.path[:0] = [str(ROOT / "scripts" / "analysis"), str(ROOT / "scripts" / "exploration")]  # its imports
    spec.loader.exec_module(b)  # load Feats
    p = inputs["panel"][inputs["panel"]["in_S2"]].copy()  # S2, as in the baselines
    p["m"] = pd.PeriodIndex(p["month"], freq="M")  # periods
    Y = p.pivot(index="district", columns="m", values="y").sort_index(axis=1)  # district x month
    F = b.Feats(Y, pd.Period("2018-01", "M"))  # frozen feature class
    origins = ["2020-06", "2023-11"]  # two development origins
    X = build_design_matrix(inputs, origins).set_index(["district", "origin"])  # new matrix
    for t in origins:  # compare at each origin
        ref = F.at(pd.Period(t, "M") - 2)  # cutoff t - 2
        new = X.xs(t, level="origin").loc[ref.index]  # same S2 districts
        for c in ["z_last", "z_m3", "z_m12", "z_dmean", "vol", "med6"]:  # B3-structure features
            assert np.allclose(new[c], ref[c], equal_nan=True), f"{c} differs at {t}"
        target = pd.Period(t, "M") + 1  # h = 2 target month
        seas = ref[f"seas{target.month}"].fillna(ref["z_dmean"])  # baselines' seasonal term
        assert np.allclose(new["seas_h2"], seas, equal_nan=True)  # same


def _truncate(inp: dict, origin: str, tmp: Path) -> dict:  # remove everything published after the origin
    """Copy of the inputs keeping only months strictly before the origin (and ONI/DMI files cut likewise)."""
    o = pd.Period(origin, "M")  # origin
    out = dict(inp)  # shallow copy
    for k in ("panel", "chirps", "era5land", "ndvi", "acled", "prices"):  # monthly tables
        d = inp[k]  # table
        out[k] = d[pd.PeriodIndex(d["month"], freq="M") < o]  # months before the origin
    out["fews"] = inp["fews"][pd.PeriodIndex(inp["fews"]["report_month"], freq="M") < o]  # reports before origin
    oni = pd.read_csv(inp["oni_txt"], sep=r"\s+")  # ONI table
    keep = (oni["YR"] < o.year - 1)  # conservative cut: drop seasons that may end at or after the origin
    oni[keep | (oni["YR"] == o.year - 1)].to_csv(tmp / "oni.txt", sep=" ", index=False)  # write truncated copy
    out["oni_txt"] = str(tmp / "oni.txt")  # use it
    return out  # truncated inputs


@needs_data
@pytest.mark.parametrize("origin", ["2021-06", "2025-03"])  # one development and one V2 origin
def test_truncation_invariance(inputs, origin, tmp_path):  # the strongest leakage test
    full = build_design_matrix(inputs, [origin])  # with all data
    cut = build_design_matrix(_truncate(inputs, origin, tmp_path), [origin])  # with data before the origin only
    cols = [c for c in full.columns if c not in ("oni", "cut_oni")]  # ONI checked separately (season file)
    pd.testing.assert_frame_equal(full[cols], cut[cols], check_dtype=False)  # identical row
    assert (check_no_leakage(full)["violations"] == 0).all()  # and the cutoff check passes


@needs_data
def test_dmi_ersst_agrees_with_hadisst_and_is_current():  # new DMI source: same index, more recent
    c = pd.read_csv(ROOT / "outputs" / "d3" / "dmi_ersst_vs_hadisst.csv")  # comparison written by d3_update_indices
    assert c["dmi_ersst"].corr(c["dmi_hadisst"]) > 0.8  # same physical index from two SST products
    s = pd.read_csv(ROOT / "data" / "interim" / "predictors" / "dmi_ersst_month.csv")  # ERSSTv5 DMI
    assert s["month"].max() >= "2026-10"  # covers the V3 origins (cutoff t-2)
