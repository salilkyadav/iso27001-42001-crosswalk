from __future__ import annotations

import csv
import io
import json
import uuid
from datetime import datetime, timezone

from isomap.models import DataStore, OSCAL_RELATIONSHIP_MAP

# Namespace for isomap-specific properties and the custom 'related-to' relationship.
ISOMAP_NS = "https://github.com/salilkyadav/iso27001-42001-crosswalk/ns"
# Relationship values defined by the OSCAL Control Mapping Model.
OSCAL_STANDARD_RELATIONSHIPS = frozenset({
    "equivalent-to",
    "equal-to",
    "subset-of",
    "superset-of",
    "intersects-with",
    "no-relationship",
})
from isomap.query import lookup_control


def _select_crosswalks(store: DataStore, crosswalk_id: str | None = None):
    if crosswalk_id is None:
        return list(store.crosswalks.values())
    if crosswalk_id not in store.crosswalks:
        raise KeyError(
            f"Unknown crosswalk '{crosswalk_id}'. Available: {', '.join(sorted(store.crosswalks))}"
        )
    return [store.crosswalks[crosswalk_id]]


def export_csv(store: DataStore, crosswalk_id: str | None = None) -> str:
    """Export one or all crosswalks to RFC 4180 CSV."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow([
        "crosswalk_id",
        "source_framework",
        "source_id",
        "source_topic",
        "target_framework",
        "target_id",
        "target_topic",
        "relationship",
        "confidence",
        "provenance",
        "nist_reference_label",
        "source_citation",
        "rationale",
        "shared_evidence",
    ])
    for cw in _select_crosswalks(store, crosswalk_id):
        src_cat = store.catalogs[cw.source_framework]
        tgt_cat = store.catalogs[cw.target_framework]
        for m in cw.mappings:
            writer.writerow([
                cw.crosswalk_id,
                cw.source_framework,
                m.source_id,
                src_cat.controls[m.source_id].topic,
                cw.target_framework,
                m.target_id,
                tgt_cat.controls[m.target_id].topic,
                m.relationship,
                m.confidence,
                m.provenance,
                m.nist_reference_label or "",
                m.source_citation,
                m.rationale,
                "; ".join(m.shared_evidence),
            ])
    return buf.getvalue()


def export_markdown(store: DataStore, crosswalk_id: str | None = None) -> str:
    """Export one or all crosswalks to formatted Markdown tables."""
    lines: list[str] = []
    for cw in _select_crosswalks(store, crosswalk_id):
        src_cat = store.catalogs[cw.source_framework]
        tgt_cat = store.catalogs[cw.target_framework]
        lines.append(f"## {cw.title}")
        lines.append("")
        lines.append(f"- **Crosswalk ID:** `{cw.crosswalk_id}`")
        lines.append(f"- **Source:** {src_cat.framework} (`{cw.source_framework}`)")
        lines.append(f"- **Target:** {tgt_cat.framework} (`{cw.target_framework}`)")
        lines.append(f"- **Mappings:** {len(cw.mappings)}")
        lines.append(f"- **License:** {cw.license}")
        lines.append("")
        lines.append("| Source ID | Source Topic | Target ID | Target Topic | Relationship | Confidence | Provenance | Rationale |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for m in cw.mappings:
            s_topic = src_cat.controls[m.source_id].topic.replace("|", "\\|")
            t_topic = tgt_cat.controls[m.target_id].topic.replace("|", "\\|")
            rat = m.rationale.replace("|", "\\|")
            lines.append(
                f"| {m.source_id} | {s_topic} | {m.target_id} | {t_topic} | "
                f"{m.relationship} | {m.confidence} | {m.provenance} | {rat} |"
            )
        lines.append("")
    return "\n".join(lines)


def export_oscal_mapping(store: DataStore, crosswalk_id: str | None = None) -> str:
    """Export crosswalk(s) as an OSCAL Control Mapping Model JSON (mapping-collection)."""
    cws = _select_crosswalks(store, crosswalk_id)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    collection_uuid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"iso27001-42001-crosswalk:{crosswalk_id or 'all'}"))

    mapping_blocks = []
    for cw in cws:
        src_cat = store.catalogs[cw.source_framework]
        tgt_cat = store.catalogs[cw.target_framework]
        maps = []
        for idx, m in enumerate(cw.mappings, start=1):
            map_uuid = str(
                uuid.uuid5(
                    uuid.NAMESPACE_URL,
                    f"iso27001-42001-crosswalk:{cw.crosswalk_id}:{m.source_id}:{m.target_id}",
                )
            )
            props = [
                {"name": "confidence", "ns": ISOMAP_NS, "value": m.confidence},
                {"name": "provenance", "ns": ISOMAP_NS, "value": m.provenance},
                {"name": "source-citation", "ns": ISOMAP_NS, "value": m.source_citation},
            ]
            for ev in m.shared_evidence:
                props.append({"name": "shared-evidence", "ns": ISOMAP_NS, "value": ev})
            if m.nist_reference_label:
                props.append({"name": "nist-reference-label", "ns": ISOMAP_NS, "value": m.nist_reference_label})
            relationship = OSCAL_RELATIONSHIP_MAP.get(m.relationship, "intersects-with")
            entry: dict = {
                "uuid": map_uuid,
            }
            if relationship not in OSCAL_STANDARD_RELATIONSHIPS:
                # 'related-to' is not in the OSCAL relationship vocabulary, so qualify it
                # with this project's namespace, which OSCAL permits for custom values.
                entry["ns"] = ISOMAP_NS
            entry.update({
                "relationship": relationship,
                "sources": [{"type": "control", "id-ref": m.source_id}],
                "targets": [{"type": "control", "id-ref": m.target_id}],
                "props": props,
                "remarks": m.rationale,
            })
            maps.append(entry)

        method = "human"
        mapping_blocks.append({
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_URL, f"iso27001-42001-crosswalk:block:{cw.crosswalk_id}")),
            "mapping-description": cw.provenance_summary,
            "source-resource": {
                "type": "catalog",
                "href": src_cat.source_url or f"urn:isomap:catalog:{cw.source_framework}",
                "remarks": f"{src_cat.framework} ({cw.source_framework})",
            },
            "target-resource": {
                "type": "catalog",
                "href": tgt_cat.source_url or f"urn:isomap:catalog:{cw.target_framework}",
                "remarks": f"{tgt_cat.framework} ({cw.target_framework})",
            },
            "props": [
                {"name": "crosswalk-id", "ns": ISOMAP_NS, "value": cw.crosswalk_id},
                {"name": "mapping-method", "ns": ISOMAP_NS, "value": method},
            ],
            "maps": maps,
        })

    doc = {
        "mapping-collection": {
            "uuid": collection_uuid,
            "metadata": {
                "title": cws[0].title if len(cws) == 1 else "ISO/IEC 27001:2022 & ISO/IEC 42001:2023 Control Crosswalk Collection",
                "last-modified": now_iso,
                "version": "0.1.0",
                "oscal-version": "1.2.3",
                "remarks": (
                    "Generated by isomap (https://github.com/salilkyadav/iso27001-42001-crosswalk). "
                    "Mapping data is licensed under CC BY 4.0. ISO control identifiers are referenced without reproducing copyrighted ISO text."
                ),
            },
            "provenance": {
                "method": "human",
                "matching-rationale": "semantic",
                "status": "complete",
                "mapping-description": "Combines official NIST CSF 2.0 OLIR informative references with practitioner author-judgement mappings.",
            },
            # OSCAL JSON collapses a single mapping to an object; arrays must hold 2+ items.
            "mappings": mapping_blocks[0] if len(mapping_blocks) == 1 else mapping_blocks,
        }
    }
    return json.dumps(doc, indent=2) + "\n"


SOA_HEADER_FIELDS: tuple[tuple[str, str], ...] = (
    ("Document title", "Combined Statement of Applicability (SoA) starter: ISMS (ISO/IEC 27001:2022) and AIMS (ISO/IEC 42001:2023)"),
    ("Document ID", "[Complete: e.g. SOA-001]"),
    ("SoA version", "[Complete: e.g. 0.1 draft]"),
    ("Document status", "Draft starter - not approved"),
    ("Organization", "[Complete: legal entity name]"),
    ("ISMS scope", "[Complete: scope of the information security management system, ISO/IEC 27001 clause 4.3]"),
    ("AIMS scope", "[Complete: scope of the AI management system, ISO/IEC 42001 clause 4.3]"),
    ("ISMS reference", "ISO/IEC 27001:2022 (Annex A controls)"),
    ("AIMS reference", "ISO/IEC 42001:2023 (Annex A controls)"),
    ("Risk assessment reference", "[Complete: risk assessment and risk treatment methodology, version and date]"),
    ("Document owner", "[Complete: role accountable for maintaining this SoA]"),
    ("Prepared by", "[Complete: name and role]"),
    ("Reviewed by", "[Complete: name and role]"),
    ("Approved by", "[Complete: name and role of approving authority]"),
    ("Approval date", "[Complete: YYYY-MM-DD]"),
    ("Effective date", "[Complete: YYYY-MM-DD]"),
    ("Next review date", "[Complete: YYYY-MM-DD]"),
    ("Classification", "[Complete: e.g. Internal]"),
)

SOA_COLUMNS: tuple[str, ...] = (
    "Standard",
    "Control ID",
    "Domain",
    "Topic (Paraphrased)",
    "Summary (Paraphrased)",
    "Applicable (Yes/No)",
    "Reason Control Is Necessary",
    "Inclusion/Exclusion Justification",
    "Implementation Status",
    "Control Owner",
    "Evidence Reference",
    "Crosswalked ISO Counterparts",
    "NIST CSF 2.0 Refs",
    "NIST AI RMF 1.0 Refs",
    "Suggested Shared Evidence",
    "Last Reviewed",
    "Audit Notes",
)


def generate_soa_csv(store: DataStore, include_header: bool = True) -> str:
    """Generate a combined ISMS (ISO 27001:2022) + AIMS (ISO 42001:2023) Statement of Applicability starter CSV.

    The file starts with a document-control header block (scope, standard editions, SoA version,
    owner, review and approval, dates), followed by a blank line and the control register.
    The register records, for every Annex A control of both standards, whether it is applicable,
    why it is necessary, the justification for including or excluding it, and its implementation
    status, as ISO/IEC 27001 clause 6.1.3 d) expects of a Statement of Applicability.
    """
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    if include_header:
        writer.writerow(["Field", "Value"])
        for field_name, value in SOA_HEADER_FIELDS:
            writer.writerow([field_name, value])
        writer.writerow([])
    writer.writerow(list(SOA_COLUMNS))

    for fw_id in ("iso27001_2022", "iso42001_2023"):
        cat = store.catalogs[fw_id]
        other_iso = "iso42001_2023" if fw_id == "iso27001_2022" else "iso27001_2022"
        for cid in cat.ordered_ids:
            ctrl = cat.controls[cid]
            res_list = lookup_control(store, cid, framework=fw_id)
            hits = res_list[0].mappings if res_list else ()
            iso_refs = sorted({f"{h.target_control.id} ({h.relationship})" for h in hits if h.target_framework == other_iso})
            csf_refs = sorted({h.target_control.id for h in hits if h.target_framework == "nist_csf_2_0"})
            ai_refs = sorted({h.target_control.id for h in hits if h.target_framework == "nist_ai_rmf_1_0"})
            evidence = sorted({ev for h in hits for ev in h.shared_evidence})
            writer.writerow([
                cat.framework,
                ctrl.id,
                ctrl.domain,
                ctrl.topic,
                ctrl.summary,
                "TBD",
                "[Complete: risk assessment / legal or regulatory requirement / contractual obligation / business requirement]",
                "",
                "Not Started",
                "",
                "",
                "; ".join(iso_refs),
                "; ".join(csf_refs),
                "; ".join(ai_refs),
                "; ".join(evidence),
                "",
                "",
            ])
    return buf.getvalue()
