from __future__ import annotations

from isomap.loader import load_store
from isomap.validate import validate_all


def test_schema_and_referential_integrity():
    errors = validate_all()
    assert errors == [], f"Validation errors: {errors}"


def test_iso27001_complete_93_controls():
    store = load_store()
    cat = store.catalogs["iso27001_2022"]
    assert len(cat.controls) == 93
    expected = (
        [f"A.5.{i}" for i in range(1, 38)]
        + [f"A.6.{i}" for i in range(1, 9)]
        + [f"A.7.{i}" for i in range(1, 15)]
        + [f"A.8.{i}" for i in range(1, 35)]
    )
    assert list(cat.ordered_ids) == expected


def test_iso42001_complete_38_controls():
    store = load_store()
    cat = store.catalogs["iso42001_2023"]
    assert len(cat.controls) == 38
    expected = [
        "A.2.2", "A.2.3", "A.2.4",
        "A.3.2", "A.3.3",
        "A.4.2", "A.4.3", "A.4.4", "A.4.5", "A.4.6",
        "A.5.2", "A.5.3", "A.5.4", "A.5.5",
        "A.6.1.2", "A.6.1.3", "A.6.2.2", "A.6.2.3", "A.6.2.4", "A.6.2.5", "A.6.2.6", "A.6.2.7", "A.6.2.8",
        "A.7.2", "A.7.3", "A.7.4", "A.7.5", "A.7.6",
        "A.8.2", "A.8.3", "A.8.4", "A.8.5",
        "A.9.2", "A.9.3", "A.9.4",
        "A.10.2", "A.10.3", "A.10.4",
    ]
    assert list(cat.ordered_ids) == expected


def test_nist_catalog_counts():
    store = load_store()
    assert len(store.catalogs["nist_csf_2_0"].controls) == 106
    assert len(store.catalogs["nist_ai_rmf_1_0"].controls) == 72


def test_full_coverage_of_27001_and_42001():
    store = load_store()
    cw_olir = store.crosswalks["iso27001_to_nist_csf2"]
    covered_27 = {m.source_id for m in cw_olir.mappings}
    assert len(covered_27) == 93
    assert all(m.provenance == "nist_olir_official" for m in cw_olir.mappings)

    cw_airmf = store.crosswalks["iso42001_to_nist_airmf"]
    covered_42 = {m.source_id for m in cw_airmf.mappings}
    assert len(covered_42) == 38
    assert all(m.provenance == "author_judgement" for m in cw_airmf.mappings)


def test_iso_catalogs_marked_original_paraphrase():
    store = load_store()
    for fw_id in ("iso27001_2022", "iso42001_2023"):
        cat = store.catalogs[fw_id]
        assert all(c.text_origin == "original_paraphrase" for c in cat.controls.values())
