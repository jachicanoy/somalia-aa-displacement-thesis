"""District-name harmonisation: every source must map the same district to the same key."""
from somdisp.districts import CROSSWALK, PARENT, key, norm  # functions and tables under test


def test_norm_removes_spaces_accents_and_case():  # canonical spelling
    assert norm("Belet Weyne") == "beletweyne"  # spaces and capitals removed
    assert norm("Bu'aale") == "buaale"  # apostrophe removed
    assert norm("Ceel Afweyn 2") == "ceelafweyn"  # digits removed


def test_known_spelling_variants_share_one_key():  # crosswalk merges spelling variants only
    assert key("Beledweyne") == key("Belet Weyne") == key("Beletweyn") == "beletweyne"  # three spellings
    assert key("Baydhaba") == key("Baidoa") == "baidoa"  # Somali and English names
    assert key("Kismaayo") == key("Kismayo") == "kismayo"  # two spellings


def test_key_is_idempotent():  # applying key twice must not change anything
    for raw in list(CROSSWALK) + list(CROSSWALK.values()):  # every entry of the crosswalk
        assert key(key(raw)) == key(raw)  # stable mapping


def test_crosswalk_targets_are_not_sources_of_other_targets():  # no chains a -> b -> c
    for target in CROSSWALK.values():  # each harmonised key
        assert CROSSWALK.get(target, target) == target  # maps to itself or is absent


def test_parent_rule_points_to_existing_keys():  # Badhan/Dhahar parents must be real keys
    for child, parent in PARENT.items():  # each child district
        assert child != parent and key(parent) == parent  # different district, already harmonised
