from __future__ import annotations

import csv
import io
import json

from isomap.exporters import (
    export_csv,
    export_markdown,
    export_oscal_mapping,
    generate_soa_csv,
)
from isomap.loader import load_store


def test_export_csv_all():
    store = load_store()
    text = export_csv(store)
    rows = list(csv.DictReader(io.StringIO(text)))
    assert len(rows) == 460
    assert rows[0]["provenance"] in ("nist_olir_official", "author_judgement")


def test_export_markdown_single_crosswalk():
    store = load_store()
    md = export_markdown(store, "iso42001_to_iso27001")
    assert "## ISO/IEC 42001:2023 Annex A to ISO/IEC 27001:2022 Annex A Crosswalk" in md
    assert "| A.2.2 |" in md


def test_export_oscal_mapping_structure():
    store = load_store()
    raw = export_oscal_mapping(store, "iso42001_to_iso27001")
    doc = json.loads(raw)
    mc = doc["mapping-collection"]
    assert mc["metadata"]["oscal-version"] == "1.2.3"
    assert isinstance(mc["mappings"], dict)
    maps = mc["mappings"]["maps"]
    assert len(maps) == 51
    assert maps[0]["relationship"] in (
        "equivalent-to", "subset-of", "superset-of", "intersects-with", "related-to"
    )
    assert maps[0]["sources"][0]["id-ref"] == "A.2.2"


def test_generate_soa_csv():
    store = load_store()
    text = generate_soa_csv(store)
    rows = list(csv.DictReader(io.StringIO(text)))
    # 93 ISO 27001 + 38 ISO 42001 = 131 controls
    assert len(rows) == 131
    ids_27 = [r for r in rows if r["Standard"] == "ISO/IEC 27001:2022 Annex A"]
    ids_42 = [r for r in rows if r["Standard"] == "ISO/IEC 42001:2023 Annex A"]
    assert len(ids_27) == 93
    assert len(ids_42) == 38
    a22 = next(r for r in ids_42 if r["Control ID"] == "A.2.2")
    assert "A.5.1" in a22["Crosswalked ISO Counterparts"]
    assert "GOVERN 1.2" in a22["NIST AI RMF 1.0 Refs"]


def test_export_oscal_custom_props_are_namespaced():
    store = load_store()
    doc = json.loads(export_oscal_mapping(store))
    blocks = doc["mapping-collection"]["mappings"]
    assert isinstance(blocks, list) and len(blocks) == 4
    for block in blocks:
        assert "relationship-description" not in block
        assert "mapping-description" in block
        for prop in block.get("props", []):
            assert "ns" in prop
        for entry in block["maps"]:
            for prop in entry.get("props", []):
                assert "ns" in prop
            if entry["relationship"] == "related-to":
                assert "ns" in entry


def test_export_oscal_single_crosswalk_is_object():
    store = load_store()
    doc = json.loads(export_oscal_mapping(store, "iso27001_to_nist_csf2"))
    assert isinstance(doc["mapping-collection"]["mappings"], dict)
