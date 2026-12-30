from __future__ import annotations

from dataclasses import dataclass, field


INVERSE_RELATIONSHIP: dict[str, str] = {
    "equivalent": "equivalent",
    "subset": "superset",
    "superset": "subset",
    "intersects": "intersects",
    "related": "related",
}

OSCAL_RELATIONSHIP_MAP: dict[str, str] = {
    "equivalent": "equivalent-to",
    "subset": "subset-of",
    "superset": "superset-of",
    "intersects": "intersects-with",
    "related": "related-to",
}

FRAMEWORK_ALIASES: dict[str, str] = {
    "27001": "iso27001_2022",
    "iso27001": "iso27001_2022",
    "iso27001_2022": "iso27001_2022",
    "42001": "iso42001_2023",
    "iso42001": "iso42001_2023",
    "iso42001_2023": "iso42001_2023",
    "csf": "nist_csf_2_0",
    "csf2": "nist_csf_2_0",
    "nist_csf": "nist_csf_2_0",
    "nist_csf_2_0": "nist_csf_2_0",
    "airmf": "nist_ai_rmf_1_0",
    "ai-rmf": "nist_ai_rmf_1_0",
    "nist_ai_rmf": "nist_ai_rmf_1_0",
    "nist_ai_rmf_1_0": "nist_ai_rmf_1_0",
}


def normalize_framework_id(name: str) -> str:
    key = name.strip().lower().replace("-", "_")
    if key in FRAMEWORK_ALIASES:
        return FRAMEWORK_ALIASES[key]
    if name.strip().lower() in FRAMEWORK_ALIASES:
        return FRAMEWORK_ALIASES[name.strip().lower()]
    return name.strip()


def invert_relationship(rel: str) -> str:
    return INVERSE_RELATIONSHIP.get(rel, rel)


@dataclass(frozen=True)
class Control:
    id: str
    domain: str
    topic: str
    summary: str
    framework_id: str
    category: str | None = None
    text_origin: str = "original_paraphrase"


@dataclass(frozen=True)
class Catalog:
    framework: str
    framework_id: str
    version: str
    copyright_notice: str
    license: str
    controls: dict[str, Control]
    ordered_ids: tuple[str, ...]
    published_year: int | None = None
    source_url: str | None = None


@dataclass(frozen=True)
class Mapping:
    crosswalk_id: str
    source_framework: str
    target_framework: str
    source_id: str
    target_id: str
    relationship: str
    confidence: str
    provenance: str
    source_citation: str
    rationale: str
    shared_evidence: tuple[str, ...] = field(default_factory=tuple)
    nist_reference_label: str | None = None


@dataclass(frozen=True)
class Crosswalk:
    crosswalk_id: str
    title: str
    source_framework: str
    target_framework: str
    version: str
    license: str
    provenance_summary: str
    mappings: tuple[Mapping, ...]
    source_references: tuple[dict[str, str], ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class DataStore:
    catalogs: dict[str, Catalog]
    crosswalks: dict[str, Crosswalk]
