"""Acceptance tests for CHG-003 — MIT licence and README status."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_a1_license_is_mit_with_2026_copyright():
    text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert text.lstrip().startswith("MIT License")
    assert "Copyright (c) 2026 Tim Hoatson" in text
    assert "Permission is hereby granted, free of charge" in text


def test_a2_readme_status_records_gate_built_and_merged():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "## Status — 6 December 2026" in text
    assert "The completion gate is built and merged." in text
    assert "CHG-000" in text
    assert "CHG-001" in text
