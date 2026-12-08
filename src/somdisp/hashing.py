"""SHA-256 fingerprints of files and the data/MANIFEST.sha256 of data/raw (CLAUDE.md §2)."""
from __future__ import annotations  # modern type hints on Python 3.10

import hashlib  # standard-library cryptographic hashes
from pathlib import Path  # file paths

from .config import RAW, ROOT  # repository root and raw-data folder

MANIFEST = ROOT / "data" / "MANIFEST.sha256"  # one line per raw file: '<sha256>  <relative path>'


def sha256(path: Path, chunk: int = 1 << 20) -> str:  # hash a file without loading it whole
    """Return the hexadecimal SHA-256 of a file, reading it in 1 MiB blocks."""
    h = hashlib.sha256()  # empty hash object
    with Path(path).open("rb") as fh:  # open in binary mode: hash the exact bytes
        while block := fh.read(chunk):  # read the next block until the file ends
            h.update(block)  # feed the block into the hash
    return h.hexdigest()  # 64-character hexadecimal digest


def raw_files() -> list[Path]:  # list every original data file
    """All files under data/raw, excluding placeholders and Office lock files (~$*)."""
    return sorted(  # sorted so that the manifest is deterministic
        p for p in RAW.rglob("*")  # walk data/raw recursively
        if p.is_file() and p.name != ".gitkeep" and not p.name.startswith("~$")  # keep real files only
    )


def build_manifest() -> int:  # (re)write data/MANIFEST.sha256
    """Write the manifest and return the number of entries."""
    lines = [f"{sha256(p)}  {p.relative_to(ROOT).as_posix()}" for p in raw_files()]  # 'hash  path' lines
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")  # one file, trailing newline
    return len(lines)  # number of files fingerprinted


def check_manifest() -> list[str]:  # compare data/raw with the manifest
    """Return a list of problems (MISSING / CHANGED / UNTRACKED); empty list means OK."""
    expected = {}  # relative path -> expected digest
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():  # each manifest line
        digest, rel = line.split("  ", 1)  # two spaces separate digest and path
        expected[rel] = digest  # remember the expected hash
    problems = []  # collected problems
    for rel, digest in expected.items():  # every file that should exist
        p = ROOT / rel  # absolute path
        if not p.exists():  # file deleted or moved
            problems.append(f"MISSING   {rel}")  # report it
        elif sha256(p) != digest:  # content changed since the manifest was written
            problems.append(f"CHANGED   {rel}")  # report it
    for p in raw_files():  # every file actually present
        rel = p.relative_to(ROOT).as_posix()  # its relative path
        if rel not in expected:  # present on disk but not in the manifest
            problems.append(f"UNTRACKED {rel}")  # report it
    return problems  # empty list = data/raw matches the manifest
