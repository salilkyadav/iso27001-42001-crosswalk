from __future__ import annotations

from dataclasses import dataclass

from isomap.models import (
    Control,
    DataStore,
    invert_relationship,
    normalize_framework_id,
)


@dataclass(frozen=True)
class ResolvedMapping:
    crosswalk_id: str
    direction: str  # "forward" or "reverse"
    target_framework: str
    target_control: Control
    relationship: str
    confidence: str
    provenance: str
    source_citation: str
    rationale: str
    shared_evidence: tuple[str, ...]


@dataclass(frozen=True)
class LookupResult:
    control: Control
    framework_name: str
    mappings: tuple[ResolvedMapping, ...]


@dataclass(frozen=True)
class GapReport:
    source_framework: str
    target_framework: str
    total_source_controls: int
    mapped_count: int
    unmapped_controls: tuple[Control, ...]

    @property
    def coverage_pct(self) -> float:
        if self.total_source_controls == 0:
            return 0.0
        return round((self.mapped_count / self.total_source_controls) * 100.0, 1)


def _match_control_id(catalog_ids: tuple[str, ...], query: str) -> str | None:
    q = query.strip()
    if q in catalog_ids:
        return q
    q_upper = q.upper()
    for cid in catalog_ids:
        if cid.upper() == q_upper:
            return cid
    return None


def lookup_control(
    store: DataStore,
    control_id: str,
    framework: str | None = None,
    target_framework: str | None = None,
    provenance: str | None = None,
) -> list[LookupResult]:
    """Look up a control and all bidirectional mappings across loaded crosswalks."""
    fw_filter = normalize_framework_id(framework) if framework else None
    tgt_filter = normalize_framework_id(target_framework) if target_framework else None

    matched_controls: list[tuple[str, Control]] = []
    for fw_id, cat in store.catalogs.items():
        if fw_filter and fw_id != fw_filter:
            continue
        cid = _match_control_id(cat.ordered_ids, control_id)
        if cid is not None:
            matched_controls.append((fw_id, cat.controls[cid]))

    results: list[LookupResult] = []
    for fw_id, ctrl in matched_controls:
        hits: list[ResolvedMapping] = []
        for cw in store.crosswalks.values():
            if cw.source_framework == fw_id:
                if tgt_filter and cw.target_framework != tgt_filter:
                    continue
                for m in cw.mappings:
                    if m.source_id != ctrl.id:
                        continue
                    if provenance and m.provenance != provenance:
                        continue
                    t_ctrl = store.catalogs[cw.target_framework].controls[m.target_id]
                    hits.append(
                        ResolvedMapping(
                            crosswalk_id=cw.crosswalk_id,
                            direction="forward",
                            target_framework=cw.target_framework,
                            target_control=t_ctrl,
                            relationship=m.relationship,
                            confidence=m.confidence,
                            provenance=m.provenance,
                            source_citation=m.source_citation,
                            rationale=m.rationale,
                            shared_evidence=m.shared_evidence,
                        )
                    )
            elif cw.target_framework == fw_id:
                if tgt_filter and cw.source_framework != tgt_filter:
                    continue
                for m in cw.mappings:
                    if m.target_id != ctrl.id:
                        continue
                    if provenance and m.provenance != provenance:
                        continue
                    t_ctrl = store.catalogs[cw.source_framework].controls[m.source_id]
                    hits.append(
                        ResolvedMapping(
                            crosswalk_id=cw.crosswalk_id,
                            direction="reverse",
                            target_framework=cw.source_framework,
                            target_control=t_ctrl,
                            relationship=invert_relationship(m.relationship),
                            confidence=m.confidence,
                            provenance=m.provenance,
                            source_citation=m.source_citation,
                            rationale=m.rationale,
                            shared_evidence=m.shared_evidence,
                        )
                    )
        results.append(
            LookupResult(
                control=ctrl,
                framework_name=store.catalogs[fw_id].framework,
                mappings=tuple(hits),
            )
        )
    return results


def find_gaps(store: DataStore, source_framework: str, target_framework: str) -> GapReport:
    """Return controls in source_framework that have no counterpart in target_framework."""
    src_fw = normalize_framework_id(source_framework)
    tgt_fw = normalize_framework_id(target_framework)
    if src_fw not in store.catalogs:
        raise KeyError(f"Unknown source framework: {source_framework}")
    if tgt_fw not in store.catalogs:
        raise KeyError(f"Unknown target framework: {target_framework}")

    mapped_ids: set[str] = set()
    for cw in store.crosswalks.values():
        if cw.source_framework == src_fw and cw.target_framework == tgt_fw:
            for m in cw.mappings:
                mapped_ids.add(m.source_id)
        elif cw.source_framework == tgt_fw and cw.target_framework == src_fw:
            for m in cw.mappings:
                mapped_ids.add(m.target_id)

    src_cat = store.catalogs[src_fw]
    unmapped = tuple(src_cat.controls[cid] for cid in src_cat.ordered_ids if cid not in mapped_ids)
    return GapReport(
        source_framework=src_fw,
        target_framework=tgt_fw,
        total_source_controls=len(src_cat.ordered_ids),
        mapped_count=len(mapped_ids),
        unmapped_controls=unmapped,
    )


def compute_stats(store: DataStore) -> dict[str, object]:
    """Compute catalog counts, crosswalk coverage, and provenance breakdown."""
    catalogs_summary = {
        fw_id: {
            "framework": cat.framework,
            "version": cat.version,
            "control_count": len(cat.ordered_ids),
        }
        for fw_id, cat in store.catalogs.items()
    }
    crosswalks_summary = {}
    provenance_totals: dict[str, int] = {}
    for cw_id, cw in store.crosswalks.items():
        src_total = len(store.catalogs[cw.source_framework].ordered_ids)
        tgt_total = len(store.catalogs[cw.target_framework].ordered_ids)
        src_covered = len({m.source_id for m in cw.mappings})
        tgt_covered = len({m.target_id for m in cw.mappings})
        prov_counts: dict[str, int] = {}
        for m in cw.mappings:
            prov_counts[m.provenance] = prov_counts.get(m.provenance, 0) + 1
            provenance_totals[m.provenance] = provenance_totals.get(m.provenance, 0) + 1
        crosswalks_summary[cw_id] = {
            "title": cw.title,
            "source_framework": cw.source_framework,
            "target_framework": cw.target_framework,
            "mapping_count": len(cw.mappings),
            "source_covered": src_covered,
            "source_total": src_total,
            "source_coverage_pct": round((src_covered / src_total) * 100.0, 1) if src_total else 0.0,
            "target_covered": tgt_covered,
            "target_total": tgt_total,
            "target_coverage_pct": round((tgt_covered / tgt_total) * 100.0, 1) if tgt_total else 0.0,
            "provenance": prov_counts,
        }
    return {
        "catalogs": catalogs_summary,
        "crosswalks": crosswalks_summary,
        "total_controls": sum(len(c.ordered_ids) for c in store.catalogs.values()),
        "total_mappings": sum(len(cw.mappings) for cw in store.crosswalks.values()),
        "provenance_totals": provenance_totals,
    }
