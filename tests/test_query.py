from __future__ import annotations

import pytest

from isomap.loader import load_store
from isomap.query import compute_stats, find_gaps, lookup_control


def test_lookup_ambiguous_id_returns_both_iso_standards():
    store = load_store()
    results = lookup_control(store, "A.5.2")
    fws = {r.control.framework_id for r in results}
    assert fws == {"iso27001_2022", "iso42001_2023"}


def test_lookup_with_framework_filter_and_reverse_direction():
    store = load_store()
    res = lookup_control(store, "A.5.1", framework="27001", target_framework="42001")
    assert len(res) == 1
    hits = res[0].mappings
    assert len(hits) == 3
    # Forward was A.2.2 -> A.5.1 (subset), so reverse must be superset
    rel_by_id = {h.target_control.id: h.relationship for h in hits}
    assert rel_by_id["A.2.2"] == "superset"
    assert rel_by_id["A.2.3"] == "intersects"


def test_lookup_provenance_filter():
    store = load_store()
    olir = lookup_control(store, "A.5.1", framework="27001", provenance="nist_olir_official")
    assert len(olir[0].mappings) > 0
    assert all(m.provenance == "nist_olir_official" for m in olir[0].mappings)


def test_gaps_42001_to_27001_surfaces_true_ai_gaps():
    store = load_store()
    report = find_gaps(store, "42001", "27001")
    assert report.total_source_controls == 38
    assert report.mapped_count == 33
    unmapped_ids = [c.id for c in report.unmapped_controls]
    assert unmapped_ids == ["A.5.5", "A.7.4", "A.8.2", "A.9.3", "A.9.4"]


def test_gaps_27001_to_42001_includes_physical_controls():
    store = load_store()
    report = find_gaps(store, "27001", "42001")
    unmapped_ids = {c.id for c in report.unmapped_controls}
    assert "A.7.1" in unmapped_ids
    assert "A.8.24" in unmapped_ids


def test_gaps_invalid_framework_raises():
    store = load_store()
    with pytest.raises(KeyError):
        find_gaps(store, "nonexistent", "27001")


def test_compute_stats():
    store = load_store()
    stats = compute_stats(store)
    assert stats["total_controls"] == 93 + 38 + 106 + 72
    assert stats["total_mappings"] == 460
    assert stats["provenance_totals"]["nist_olir_official"] == 301
    assert stats["provenance_totals"]["author_judgement"] == 159
