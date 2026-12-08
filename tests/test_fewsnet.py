"""F4 builders: district parsing, Outlook-only rule, parent rule, availability lag and B1 imputation."""
import pandas as pd  # tabular data

from somdisp.fewsnet import AVAILABILITY_LAG, classification_by_report, district_of_unit, prices_by_district


def test_district_parsing_handles_commas_in_zone_names():  # zone names may contain commas
    s = pd.Series(["Addun Pastoral: Mixed Sheep & Goats, Camel, Cadaado, Galgaduud, Somalia",  # comma in zone
                   "Urban, Mogadishu, Banaadir, Somalia", "Bay Agropastoral, Baydhabo, Bay, Somalia"])  # FEWS spellings
    assert district_of_unit(s).tolist() == ["cadaado", "banadir", "baidoa"]  # third element from the end, harmonised


def _ipc_csv(tmp_path):  # synthetic FDW classification export
    rows = []  # one row per unit, report, scenario
    for doc, rep in [("Food Security Outlook, Somalia", "2020-02-01"), ("Key Message Update, Somalia", "2020-03-01")]:
        for unit, name, ph in [(1, "Z1, Badhan, Sanaag, Somalia", 3), (2, "Z2, Badhan, Sanaag, Somalia", 2)]:
            for sc in ["CS", "ML1", "ML2"]:
                rows.append({"unit_type": "fsc_admin_lhz", "geographic_unit_full_name": name, "geographic_unit": unit,
                             "source_document": doc, "scenario": sc, "classification_scale": "IPC 3.0",
                             "reporting_date": rep, "value": ph, "data_usage_policy": "Public"})
    f = tmp_path / "ipc.csv"  # temporary file
    pd.DataFrame(rows).to_csv(f, index=False, encoding="utf-8-sig")  # same encoding as FDW
    return f  # path


def test_classification_outlook_only_parent_and_lag(tmp_path):  # rules A1, parent and C
    out = classification_by_report(_ipc_csv(tmp_path))  # build
    assert set(out["report_month"]) == {"2020-02"}  # the Key Message Update is ignored (A1)
    b = out[out["district"] == "badhan"].iloc[0]  # Badhan row
    assert b["cs_max_phase"] == 3 and b["cs_share_p3"] == 0.5 and b["n_units"] == 2  # worst zone and share in 3+
    assert b["available_from"] == "2020-04"  # report Feb-2020 usable from origin Apr-2020 (lag 2)
    assert AVAILABILITY_LAG == 2  # decision C
    l = out[out["district"] == "laasqoray"].iloc[0]  # PRMN district absent from the FEWS NET map
    assert l["source"] == "parent:badhan" and l["cs_max_phase"] == 3  # takes its FEWS NET parent


def _price_csv(tmp_path):  # synthetic FDW price export: one market in region R1, none in its neighbour
    rows = []  # one row per market, product and month
    for m in ["2023-01-31", "2024-01-31"]:  # one development and one test month
        for prod, ptype, local, usd in [("Sorghum (Red)", "Retail", 10.0, 1.0), ("Casual Labor (unskilled, daily, without food)",
                                         "Wage", 50.0, 5.0), ("Rice (Parboiled)", "Retail", 20.0, 2.0)]:
            rows.append({"admin_2": "Baidoa", "market": "Baidoa", "product": prod, "price_type": ptype,
                         "period_date": m, "value": local, "common_currency_price": usd, "status": "Collected",
                         "data_usage_policy": "Public"})
    f = tmp_path / "prices.csv"  # temporary file
    pd.DataFrame(rows).to_csv(f, index=False, encoding="utf-8-sig")  # write
    return f  # path


def test_prices_tot_and_regional_imputation(tmp_path):  # terms of trade and B1
    dr = pd.DataFrame({"district": ["baidoa", "diinsoor", "hargeysa"], "region": ["Bay", "Bay", "WG"]})  # 3 districts
    out = prices_by_district(_price_csv(tmp_path), dr).set_index(["district", "month"])  # build
    own = out.loc[("baidoa", "2023-01")]  # district with a market
    assert own["tot_wage_cereal"] == 5.0 and not own["imputed"] and own["n_markets"] == 1  # 50 / 10 kg per day
    imp = out.loc[("diinsoor", "2023-01")]  # same region, no market
    assert imp["imputed"] and imp["cereal_usd"] == 1.0 and imp["imp_cereal_usd"]  # regional median (B1), flagged
    other = out.loc[("hargeysa", "2023-01")]  # another region without markets
    assert pd.isna(other["cereal_usd"]) and not other["imp_cereal_usd"]  # stays missing, never borrowed across regions
    assert own["available_from"] == "2023-03"  # price of Jan-2023 usable from origin Mar-2023 (lag 2)
