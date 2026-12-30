#!/usr/bin/env python3
"""Generate docs/crosswalk-data.json from YAML catalogs and crosswalks."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from isomap.loader import load_store
from isomap.query import compute_stats, find_gaps


def build_payload() -> dict:
    store = load_store()
    stats = compute_stats(store)
    gaps_42_27 = find_gaps(store, "iso42001_2023", "iso27001_2022")
    gaps_27_42 = find_gaps(store, "iso27001_2022", "iso42001_2023")

    catalogs = {
        fw_id: {
            "framework": cat.framework,
            "version": cat.version,
            "controls": {
                cid: {
                    "id": c.id,
                    "domain": c.domain,
                    "topic": c.topic,
                    "summary": c.summary,
                    "text_origin": c.text_origin,
                }
                for cid, c in cat.controls.items()
            },
        }
        for fw_id, cat in store.catalogs.items()
    }

    crosswalks = [
        {
            "crosswalk_id": cw.crosswalk_id,
            "title": cw.title,
            "source_framework": cw.source_framework,
            "target_framework": cw.target_framework,
            "provenance_summary": cw.provenance_summary,
            "mappings": [
                {
                    "source_id": m.source_id,
                    "target_id": m.target_id,
                    "relationship": m.relationship,
                    "confidence": m.confidence,
                    "provenance": m.provenance,
                    "source_citation": m.source_citation,
                    "rationale": m.rationale,
                    "shared_evidence": list(m.shared_evidence),
                    **({"nist_reference_label": m.nist_reference_label} if m.nist_reference_label else {}),
                }
                for m in cw.mappings
            ],
        }
        for cw in store.crosswalks.values()
    ]

    return {
        "stats": stats,
        "catalogs": catalogs,
        "crosswalks": crosswalks,
        "gaps": {
            "iso42001_to_iso27001": [
                {"id": c.id, "domain": c.domain, "topic": c.topic, "summary": c.summary}
                for c in gaps_42_27.unmapped_controls
            ],
            "iso27001_to_iso42001": [
                {"id": c.id, "domain": c.domain, "topic": c.topic, "summary": c.summary}
                for c in gaps_27_42.unmapped_controls
            ],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Exit non-zero if docs/crosswalk-data.json is out of date")
    args = parser.parse_args()

    out_path = Path(__file__).resolve().parent.parent / "docs" / "crosswalk-data.json"
    rendered = json.dumps(build_payload(), indent=2) + "\n"

    if args.check:
        if not out_path.is_file() or out_path.read_text(encoding="utf-8") != rendered:
            print("docs/crosswalk-data.json is out of date. Run: python3 scripts/build_docs_data.py", file=sys.stderr)
            return 1
        print("docs/crosswalk-data.json is up to date.")
        return 0

    out_path.write_text(rendered, encoding="utf-8")
    print(f"Wrote {out_path} ({len(rendered)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
