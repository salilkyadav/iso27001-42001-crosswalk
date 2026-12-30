from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema
import yaml

_YAML_LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

from isomap.loader import find_data_dir, find_schemas_dir, load_store


def _normalize_yaml_for_jsonschema(obj: Any) -> Any:
    """Convert YAML-native types such as datetime.date into JSON-compatible primitives."""
    return json.loads(json.dumps(obj, default=str))


def validate_all(data_dir: str | Path | None = None, schemas_dir: str | Path | None = None) -> list[str]:
    """Validate all YAML catalogs and crosswalks against JSON Schemas and referential integrity rules.

    Returns a list of error strings (empty list means valid).
    """
    errors: list[str] = []
    d_dir = find_data_dir(data_dir)
    s_dir = find_schemas_dir(schemas_dir)

    cat_schema = json.loads((s_dir / "catalog.schema.json").read_text(encoding="utf-8"))
    cw_schema = json.loads((s_dir / "crosswalk.schema.json").read_text(encoding="utf-8"))

    cat_validator = jsonschema.Draft202012Validator(cat_schema)
    cw_validator = jsonschema.Draft202012Validator(cw_schema)

    for path in sorted((d_dir / "catalogs").glob("*.yaml")):
        raw = _normalize_yaml_for_jsonschema(yaml.load(path.read_text(encoding="utf-8"), Loader=_YAML_LOADER))
        for err in cat_validator.iter_errors(raw):
            errors.append(f"{path.name}: {err.message}")
        seen_ids: set[str] = set()
        for c in raw.get("controls", []):
            cid = c.get("id")
            if cid in seen_ids:
                errors.append(f"{path.name}: duplicate control id '{cid}'")
            seen_ids.add(cid)

    for path in sorted((d_dir / "crosswalks").glob("*.yaml")):
        raw = _normalize_yaml_for_jsonschema(yaml.load(path.read_text(encoding="utf-8"), Loader=_YAML_LOADER))
        for err in cw_validator.iter_errors(raw):
            errors.append(f"{path.name}: {err.message}")

    if errors:
        return errors

    store = load_store(d_dir)
    for cw_id, cw in store.crosswalks.items():
        if cw.source_framework not in store.catalogs:
            errors.append(f"{cw_id}: unknown source_framework '{cw.source_framework}'")
            continue
        if cw.target_framework not in store.catalogs:
            errors.append(f"{cw_id}: unknown target_framework '{cw.target_framework}'")
            continue
        src_controls = store.catalogs[cw.source_framework].controls
        tgt_controls = store.catalogs[cw.target_framework].controls
        seen_pairs: set[tuple[str, str]] = set()
        for m in cw.mappings:
            if m.source_id not in src_controls:
                errors.append(f"{cw_id}: source_id '{m.source_id}' not in {cw.source_framework}")
            if m.target_id not in tgt_controls:
                errors.append(f"{cw_id}: target_id '{m.target_id}' not in {cw.target_framework}")
            pair = (m.source_id, m.target_id)
            if pair in seen_pairs:
                errors.append(f"{cw_id}: duplicate mapping pair {pair}")
            seen_pairs.add(pair)
            if m.provenance == "nist_olir_official" and not m.nist_reference_label:
                errors.append(f"{cw_id}: official mapping {pair} is missing nist_reference_label")
            if m.provenance != "nist_olir_official" and m.nist_reference_label:
                errors.append(f"{cw_id}: nist_reference_label is only valid on official NIST mappings ({pair})")

    return errors
