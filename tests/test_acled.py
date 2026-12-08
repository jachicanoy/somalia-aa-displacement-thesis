"""ACLED features: explicit zeros and the parent rule for Badhan/Dhahar."""
import pandas as pd  # tabular data

from somdisp.acled import build_acled_district_month


def test_zeros_and_parent_rule(tmp_path):  # synthetic ACLED export
    raw = tmp_path / "acled.csv"  # temporary file
    pd.DataFrame({"country": ["Somalia", "Somalia", "Kenya"],  # two Somali events, one foreign
                  "admin2": ["Ceerigaabo", "Baidoa", "Mandera"],
                  "event_date": ["2020-01-15", "2020-03-02", "2020-01-10"],
                  "event_type": ["Battles", "Riots", "Battles"],
                  "fatalities": [3, 0, 9]}).to_csv(raw, index=False)  # write it
    df = build_acled_district_month(raw, ["badhan", "baidoa", "ceerigaabo"], "2020-03").set_index(["district", "month"])
    assert df.loc[("baidoa", "2020-02"), "ev_total"] == 0  # month without events is an explicit zero
    assert df.loc[("ceerigaabo", "2020-01"), "fatalities"] == 3  # Somali event counted
    assert df.loc[("badhan", "2020-01"), "fatalities"] == 3  # Badhan inherits its parent Ceerigaabo
    assert df["fatalities"].sum() == 6  # 3 (Ceerigaabo) + 3 (Badhan copy); the Kenyan event is excluded
