"""somdisp: reproducible pipeline for the thesis on predicting internal displacement in Somalia.

Modules
-------
config        paths and frozen settings (config/config.yaml)
hashing       SHA-256 fingerprints and data/MANIFEST.sha256
districts     district-name harmonisation shared by all sources
excel         header-robust Excel reader
outcome       PSMN outcome: arrival activity, detection exposure, ADR-0002 rule, outcome panel
availability  information available at the prediction origin (anti-leakage guards)
acled         ACLED conflict features by district and month
"""
__version__ = "0.1.0"  # D1 consolidation (2026-12)
