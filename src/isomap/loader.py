from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from functools import lru_cache
import yaml

_YAML_LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

from isomap.models import Catalog, Control, Crosswalk, DataStore, Mapping


def find_data_dir(explicit: str | Path | None = None) -> Path:
    """Locate the directory containing catalogs/ and crosswalks/."""
    candidates: list[Path] = []
    if explicit is not None:
        candidates.append(Path(explicit))
    env_dir = os.environ.get("ISOMAP_DATA_DIR")
    if env_dir:
        candidates.append(Path(env_dir))
    # Repository layout when running from repo root or editable install
    pkg_dir = Path(__file__).resolve().parent
    candidates.extend([
        Path.cwd() / "data",
        pkg_dir.parent.parent / "data",
        pkg_dir / "_bundled_data",
    ])
    for cand in candidates:
        if (cand / "catalogs").is_dir() and (cand / "crosswalks").is_dir():
            return cand
    raise FileNotFoundError(
        "Could not locate isomap data directory containing 'catalogs/' and 'crosswalks/'. "
        "Pass --data-dir or set ISOMAP_DATA_DIR."
    )


def find_schemas_dir(explicit: str | Path | None = None) -> Path:
    """Locate the directory containing catalog.schema.json and crosswalk.schema.json."""
    candidates: list[Path] = []
    if explicit is not None:
        candidates.append(Path(explicit))
    pkg_dir = Path(__file__).resolve().parent
    candidates.extend([
        Path.cwd() / "schemas",
        pkg_dir.parent.parent / "schemas",
        pkg_dir / "_bundled_schemas",
    ])
    for cand in candidates:
        if (cand / "catalog.schema.json").is_file() and (cand / "crosswalk.schema.json").is_file():
            return cand
    raise FileNotFoundError("Could not locate isomap schemas directory.")


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.load(fh, Loader=_YAML_LOADER)
    if not isinstance(data, dict):
        raise ValueError(f"Expected YAML mapping in {path}")
    return data


def load_store(data_dir: str | Path | None = None) -> DataStore:
    base = find_data_dir(data_dir).resolve()
    return _load_store_cached(base)


@lru_cache(maxsize=4)
def _load_store_cached(base: Path) -> DataStore:
    catalogs: dict[str, Catalog] = {}
    for path in sorted((base / "catalogs").glob("*.yaml")):
        raw = _load_yaml(path)
        fw_id = raw["framework_id"]
        controls: dict[str, Control] = {}
        ordered_ids: list[str] = []
        for item in raw["controls"]:
            ctrl = Control(
                id=item["id"],
                domain=item["domain"],
                topic=item["topic"],
                summary=item["summary"],
                framework_id=fw_id,
                category=item.get("category"),
                text_origin=item.get("text_origin", "original_paraphrase"),
            )
            controls[ctrl.id] = ctrl
            ordered_ids.append(ctrl.id)
        catalogs[fw_id] = Catalog(
            framework=raw["framework"],
            framework_id=fw_id,
            version=str(raw["version"]),
            published_year=raw.get("published_year"),
            source_url=raw.get("source_url"),
            copyright_notice=raw["copyright_notice"],
            license=raw["license"],
            controls=controls,
            ordered_ids=tuple(ordered_ids),
        )

    crosswalks: dict[str, Crosswalk] = {}
    for path in sorted((base / "crosswalks").glob("*.yaml")):
        raw = _load_yaml(path)
        cw_id = raw["crosswalk_id"]
        src_fw = raw["source_framework"]
        tgt_fw = raw["target_framework"]
        mappings = tuple(
            Mapping(
                crosswalk_id=cw_id,
                source_framework=src_fw,
                target_framework=tgt_fw,
                source_id=m["source_id"],
                target_id=m["target_id"],
                relationship=m["relationship"],
                confidence=m["confidence"],
                provenance=m["provenance"],
                source_citation=m["source_citation"],
                rationale=m["rationale"],
                shared_evidence=tuple(m.get("shared_evidence", ())),
                nist_reference_label=m.get("nist_reference_label"),
            )
            for m in raw["mappings"]
        )
        crosswalks[cw_id] = Crosswalk(
            crosswalk_id=cw_id,
            title=raw["title"],
            source_framework=src_fw,
            target_framework=tgt_fw,
            version=str(raw["version"]),
            license=raw["license"],
            provenance_summary=raw["provenance_summary"],
            mappings=mappings,
            source_references=tuple(raw.get("source_references", ())),
        )

    return DataStore(catalogs=catalogs, crosswalks=crosswalks)
