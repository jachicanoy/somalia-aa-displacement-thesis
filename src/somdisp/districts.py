"""District name harmonisation shared by every data source (PRMN/PSMN, DTM, ACLED, COD-AB).

The same Somali district is spelled differently across sources ('Belet Weyne', 'Beledweyne',
'Baydhaba' for Baidoa...). Every source is mapped to ONE key with `key()`. The crosswalk only
contains pure spelling variants of the same district, never merges of two districts.
"""
from __future__ import annotations  # modern type hints on Python 3.10

import re  # regular expressions
import unicodedata  # strip accents before keeping ascii letters

# Spelling variant (already normalised) -> harmonised key. Copied unchanged from the frozen
# P1/ADR-0002 code (scripts/analysis/p1_build_panels.py) so that results are reproduced exactly.
CROSSWALK: dict[str, str] = {
    "kismaayo": "kismayo",  # Somali vs English spelling of Kismayo
    "baydhaba": "baidoa",  # Somali name of Baidoa (ETT Bay files)
    "lasqoray": "laasqoray",  # one vs two 'a'
    "hargeisa": "hargeysa",  # English vs Somali spelling
    "beletweyne": "beletweyne", "beledweyne": "beletweyne", "beletweyn": "beletweyne",  # Belet Weyne variants
    "buaale": "buaale", "bualle": "buaale",  # Bu'aale variants
    "dhuusamarreeb": "dhuusamarreeb", "dhusamareb": "dhuusamarreeb",  # Dhuusamarreeb variants
    "qansaxdheere": "qansaxdheere",  # identity entry kept from the original code
    "bulobuurto": "buloburto", "buloburte": "buloburto", "bulaburde": "buloburto",  # Bulo Burto variants
    # Added 2026-12-08 (D2) for FEWS NET / FSNAU spellings; each is a spelling of the same district.
    # D1 regression tests confirm that none of them changes the PSMN or ACLED mapping.
    "aadanyabaal": "adanyabaal",  # Aadan Yabaal (FEWS NET)
    "baydhabo": "baidoa",  # Baydhabo = Baidoa (FEWS NET)
    "beledweyn": "beletweyne",  # Beledweyn (FEWS NET)
    "beledxaawo": "beletxaawo",  # Beled Xaawo (FEWS NET)
    "bosaaso": "bossaso",  # Bosaaso (FEWS NET)
    "butinle": "burtinle",  # Butinle (FEWS NET)
    "caynaba": "caynabo",  # Caynaba (FEWS NET)
    "gabiley": "gebiley",  # Gabiley (FEWS NET)
    "goldogob": "galdogob",  # Goldogob (FEWS NET)
    "lughaya": "lughaye",  # Lughaya (FEWS NET)
    "oodweyne": "owdweyne",  # Oodweyne (FEWS NET)
    "sheekh": "sheikh",  # Sheekh (FEWS NET)
    "talex": "taleex",  # Talex (FEWS NET)
    "tiyeglow": "tayeeglow",  # Tiyeglow (FEWS NET)
    "mogadishu": "banadir",  # FEWS NET names the Banadir district after its city; PRMN/ACLED use 'Banadir'
}

# PRMN districts with no COD-AB polygon and no ACLED admin2. They inherit climate/conflict values
# from the COD-AB district that contains their town (checked 2026-12-08, D1):
#   Badhan town 10.714 N, 48.335 E (Wikipedia, citing a 1951 gazetteer) -> inside Ceerigaabo, 3.8 km from its edge;
#   Dhahar town  9.749 N, 48.822 E (GeoNames id 61404)                   -> inside Laasqoray, 21 km from its edge.
# The parents are unchanged with these sourced coordinates; the frozen CHIRPS/ACLED tables stay valid.
# Caveat: Badhan lies close to the Ceerigaabo/Laasqoray boundary (sensitivity worth reporting).
PARENT: dict[str, str] = {"badhan": "ceerigaabo", "dhahar": "laasqoray"}  # child -> parent key
MISSING_TOWNS: dict[str, tuple[float, float]] = {"badhan": (48.33472, 10.71389), "dhahar": (48.82194, 9.74917)}  # (lon, lat)


def norm(name) -> str:  # canonical spelling: lower-case ascii letters only
    """'Belet Weyne' -> 'beletweyne'; accents, spaces, digits and punctuation are removed."""
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode()  # drop accents
    return re.sub(r"[^a-z]", "", s.lower())  # keep only the letters a-z


def key(name) -> str:  # harmonised district key used everywhere in the project
    """Normalise a raw district name and apply the spelling crosswalk."""
    k = norm(name)  # canonical spelling
    return CROSSWALK.get(k, k)  # replace known variants, otherwise keep as is
