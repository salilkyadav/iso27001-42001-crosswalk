from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from isomap import __version__
from isomap.exporters import (
    export_csv,
    export_markdown,
    export_oscal_mapping,
    generate_soa_csv,
)
from isomap.loader import load_store
from isomap.models import FRAMEWORK_ALIASES, normalize_framework_id
from isomap.query import compute_stats, find_gaps, lookup_control
from isomap.validate import validate_all


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="isomap",
        description="Open crosswalk CLI for ISO/IEC 27001:2022, ISO/IEC 42001:2023, NIST CSF 2.0, and NIST AI RMF 1.0.",
    )
    parser.add_argument("--version", action="version", version=f"isomap {__version__}")
    parser.add_argument("--data-dir", help="Custom path to data/ directory", default=None)

    sub = parser.add_subparsers(dest="command", required=True)

    # lookup
    p_lookup = sub.add_parser("lookup", help="Look up a control ID and its crosswalk mappings")
    p_lookup.add_argument("control_id", help="Control ID (e.g. A.5.1, A.6.2.4, GV.PO-01, 'GOVERN 1.2')")
    p_lookup.add_argument("-f", "--framework", help="Filter source framework (27001, 42001, csf2, airmf)")
    p_lookup.add_argument("-t", "--target", help="Filter target framework (27001, 42001, csf2, airmf)")
    p_lookup.add_argument("-p", "--provenance", choices=["nist_olir_official", "author_judgement"], help="Filter by mapping provenance")
    p_lookup.add_argument("--json", action="store_true", dest="as_json", help="Output as JSON")

    # gaps
    p_gaps = sub.add_parser("gaps", help="Show controls in one framework with no mapped counterpart in another")
    p_gaps.add_argument("--from", dest="source_fw", required=True, help="Source framework (27001, 42001, csf2, airmf)")
    p_gaps.add_argument("--to", dest="target_fw", required=True, help="Target framework (27001, 42001, csf2, airmf)")
    p_gaps.add_argument("--json", action="store_true", dest="as_json", help="Output as JSON")

    # stats
    p_stats = sub.add_parser("stats", help="Show catalog and crosswalk coverage statistics")
    p_stats.add_argument("--json", action="store_true", dest="as_json", help="Output as JSON")

    # export
    p_export = sub.add_parser("export", help="Export crosswalks to CSV, Markdown, or OSCAL JSON")
    p_export.add_argument("--format", choices=["csv", "markdown", "oscal"], required=True, help="Output format")
    p_export.add_argument("--crosswalk", default=None, help="Specific crosswalk ID (default: all)")
    p_export.add_argument("-o", "--output", default=None, help="Write output to file instead of stdout")

    # soa
    p_soa = sub.add_parser(
        "soa",
        help=(
            "Generate a combined ISO 27001 + ISO 42001 Statement of Applicability starter CSV "
            "(document-control header plus a control register with applicability, necessity, justification, and status columns)"
        ),
    )
    p_soa.add_argument(
        "--no-header",
        action="store_true",
        help="Omit the document-control header block and emit only the control register",
    )
    p_soa.add_argument("-o", "--output", default=None, help="Write CSV to file instead of stdout")

    # validate
    sub.add_parser("validate", help="Validate all catalogs and crosswalks against JSON Schemas and referential integrity")

    return parser


def _write_out(content: str, output_path: str | None) -> None:
    if output_path:
        Path(output_path).write_text(content, encoding="utf-8")
        print(f"Wrote {output_path}", file=sys.stderr)
    else:
        sys.stdout.write(content)


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "validate":
        errors = validate_all(data_dir=args.data_dir)
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        print("OK: All catalogs and crosswalks passed schema and referential integrity validation.")
        return 0

    try:
        return _run(args)
    except (KeyError, FileNotFoundError) as exc:
        message = exc.args[0] if isinstance(exc, KeyError) and exc.args else str(exc)
        print(f"Error: {message}", file=sys.stderr)
        return 2



REVERSE_GAP_NOTE = (
    "An ISO/IEC 27001:2022 control listed here has no ISO/IEC 42001:2023 Annex A counterpart in this crosswalk. "
    "That does not make it a gap in the AIMS: ISO 27001 controls address information security, and the "
    "ISO 42001 crosswalk only links the ISO 27001 controls that overlap with AI management. "
    "Use 'isomap gaps --from 42001 --to 27001' to see the AI-specific ISO 42001 controls that ISO 27001 does not cover."
)


def gap_note(source_framework: str, target_framework: str) -> str | None:
    """Return an explanatory note for gap directions that are easy to misread."""
    if source_framework == "iso27001_2022" and target_framework == "iso42001_2023":
        return REVERSE_GAP_NOTE
    return None


def _run(args: argparse.Namespace) -> int:
    store = load_store(args.data_dir)

    if args.command == "lookup":
        for option, value in (("--framework", args.framework), ("--target", args.target)):
            if value is not None and normalize_framework_id(value) not in store.catalogs:
                known = ", ".join(sorted(set(FRAMEWORK_ALIASES)))
                raise KeyError(f"Unknown framework '{value}' for {option}. Known values: {known}")
        results = lookup_control(
            store,
            args.control_id,
            framework=args.framework,
            target_framework=args.target,
            provenance=args.provenance,
        )
        if not results:
            print(f"No control found matching '{args.control_id}'.", file=sys.stderr)
            return 1
        if args.as_json:
            payload = [
                {
                    "framework_id": r.control.framework_id,
                    "framework": r.framework_name,
                    "id": r.control.id,
                    "domain": r.control.domain,
                    "topic": r.control.topic,
                    "summary": r.control.summary,
                    "mappings": [
                        {
                            "crosswalk_id": m.crosswalk_id,
                            "direction": m.direction,
                            "target_framework": m.target_framework,
                            "target_id": m.target_control.id,
                            "target_topic": m.target_control.topic,
                            "relationship": m.relationship,
                            "confidence": m.confidence,
                            "provenance": m.provenance,
                            "source_citation": m.source_citation,
                            "rationale": m.rationale,
                            "shared_evidence": list(m.shared_evidence),
                        }
                        for m in r.mappings
                    ],
                }
                for r in results
            ]
            print(json.dumps(payload, indent=2))
            return 0

        for idx, r in enumerate(results):
            if idx > 0:
                print("\n" + "=" * 72 + "\n")
            print(f"{r.framework_name} — {r.control.id} ({r.control.domain})")
            print(f"  Topic:   {r.control.topic}")
            print(f"  Summary: {r.control.summary}")
            print(f"  Mappings ({len(r.mappings)}):")
            if not r.mappings:
                print("    (no mapped counterparts for the selected filters)")
            for m in r.mappings:
                prov_tag = "NIST OLIR" if m.provenance == "nist_olir_official" else "Author judgement"
                print(
                    f"    -> [{m.target_framework}] {m.target_control.id} "
                    f"({m.relationship} | {m.confidence} | {prov_tag})"
                )
                print(f"       Topic: {m.target_control.topic}")
                print(f"       Why:   {m.rationale}")
                if m.shared_evidence:
                    print(f"       Reuse: {', '.join(m.shared_evidence)}")
        return 0

    if args.command == "gaps":
        report = find_gaps(store, args.source_fw, args.target_fw)
        if args.as_json:
            print(
                json.dumps(
                    {
                        "source_framework": report.source_framework,
                        "target_framework": report.target_framework,
                        "total_source_controls": report.total_source_controls,
                        "mapped_count": report.mapped_count,
                        "unmapped_count": len(report.unmapped_controls),
                        "coverage_pct": report.coverage_pct,
                        "note": gap_note(report.source_framework, report.target_framework),
                        "unmapped_controls": [
                            {
                                "id": c.id,
                                "domain": c.domain,
                                "topic": c.topic,
                                "summary": c.summary,
                            }
                            for c in report.unmapped_controls
                        ],
                    },
                    indent=2,
                )
            )
            return 0

        print(
            f"Gap Analysis: {report.source_framework} -> {report.target_framework} "
            f"({report.mapped_count}/{report.total_source_controls} mapped, {report.coverage_pct}% coverage)"
        )
        note = gap_note(report.source_framework, report.target_framework)
        if note:
            print(f"Note: {note}")
        print(f"Unmapped controls ({len(report.unmapped_controls)}):")
        for c in report.unmapped_controls:
            print(f"  - {c.id} [{c.domain}] {c.topic}: {c.summary}")
        return 0

    if args.command == "stats":
        stats = compute_stats(store)
        if args.as_json:
            print(json.dumps(stats, indent=2))
            return 0
        print("Catalogs:")
        for fw_id, info in stats["catalogs"].items():  # type: ignore[union-attr]
            print(f"  - {fw_id}: {info['framework']} ({info['control_count']} controls)")
        print("\nCrosswalks:")
        for cw_id, info in stats["crosswalks"].items():  # type: ignore[union-attr]
            print(
                f"  - {cw_id}: {info['mapping_count']} mappings | "
                f"source {info['source_covered']}/{info['source_total']} ({info['source_coverage_pct']}%) | "
                f"target {info['target_covered']}/{info['target_total']} ({info['target_coverage_pct']}%)"
            )
        print(f"\nTotal controls: {stats['total_controls']} | Total mappings: {stats['total_mappings']}")
        print(f"Provenance breakdown: {stats['provenance_totals']}")
        return 0

    if args.command == "export":
        if args.format == "csv":
            out = export_csv(store, args.crosswalk)
        elif args.format == "markdown":
            out = export_markdown(store, args.crosswalk)
        else:
            out = export_oscal_mapping(store, args.crosswalk)
        _write_out(out, args.output)
        return 0

    if args.command == "soa":
        out = generate_soa_csv(store, include_header=not args.no_header)
        _write_out(out, args.output)
        return 0

    return 2
