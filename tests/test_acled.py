"""ACLED features: explicit zeros and the parent rule for Badhan/Dhahar."""
import pandas as pd  # tabular data

from somdisp.acled import build_acled_district_month


def test_zeros_and_parent_rule(tmp_path):  # synthetic ACLED export
    raw = tmp_path / "acled.csv"  # temporary file
    pd.DataFrame({"event_id_cnty": ["SOM1", "SOM2", "KEN1", "SOM1"],  # SOM1 repeated, as in the April export
                  "country": ["Somalia", "Somalia", "Kenya", "Somalia"],  # two Somali events, one foreign
                  "admin2": ["Ceerigaabo", "Baidoa", "Mandera", "Ceerigaabo"],
                  "event_date": ["2020-01-15", "2020-03-02", "2020-01-10", "2020-01-15"],
                  "event_type": ["Battles", "Riots", "Battles", "Battles"],
                  "fatalities": [3, 0, 9, 3]}).to_csv(raw, index=False)  # write it
    df = build_acled_district_month(raw, ["badhan", "baidoa", "ceerigaabo"], "2020-03").set_index(["district", "month"])
    assert df.loc[("baidoa", "2020-02"), "ev_total"] == 0  # month without events is an explicit zero
    assert df.loc[("ceerigaabo", "2020-01"), "fatalities"] == 3  # Somali event counted
    assert df.loc[("badhan", "2020-01"), "fatalities"] == 3  # Badhan inherits its parent Ceerigaabo
    assert df["fatalities"].sum() == 6  # 3 (Ceerigaabo, counted once) + 3 (Badhan copy); Kenya excluded
    assert df.loc[("ceerigaabo", "2020-01"), "ev_battles"] == 1  # the repeated row is not counted twice
