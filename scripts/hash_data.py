"""Build or check the SHA-256 manifest of everything under data/raw.

Usage:
    python scripts/hash_data.py           # (re)write data/MANIFEST.sha256
    python scripts/hash_data.py --check   # verify files against the manifest
"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
MANIFEST = ROOT / "data" / "MANIFEST.sha256"


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def files() -> list[Path]:
    return sorted(p for p in RAW.rglob("*") if p.is_file() and p.name != ".gitkeep" and not p.name.startswith("~$"))


def build() -> None:
    lines = [f"{sha256(p)}  {p.relative_to(ROOT).as_posix()}" for p in files()]
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(lines)} entries to {MANIFEST.relative_to(ROOT)}")


def check() -> int:
    expected = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        digest, rel = line.split("  ", 1)
        expected[rel] = digest
    bad = 0
    for rel, digest in expected.items():
        p = ROOT / rel
        if not p.exists():
            print(f"MISSING  {rel}"); bad += 1
        elif sha256(p) != digest:
            print(f"CHANGED  {rel}"); bad += 1
    for p in files():
        if p.relative_to(ROOT).as_posix() not in expected:
            print(f"UNTRACKED {p.relative_to(ROOT).as_posix()}"); bad += 1
    print("OK" if not bad else f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    sys.exit(check() if ap.parse_args().check else build())
