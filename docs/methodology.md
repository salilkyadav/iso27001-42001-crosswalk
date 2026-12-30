# Mapping Methodology & Provenance

This document explains how relationships, confidence levels, and provenance are assigned across the crosswalks in `data/crosswalks/`.

## Relationship Types

Relationships follow set-theory semantics aligned with **NIST OLIR (NIST IR 8278A)** and the **OSCAL Control Mapping Model**:

| Relationship | OSCAL Equivalent | Meaning (Source → Target) |
| --- | --- | --- |
| `equivalent` | `equivalent-to` | Source and target controls achieve substantially the same governance or technical outcome. |
| `subset` | `subset-of` | Source control is narrower and largely contained within the broader target control (e.g., AI policy `A.2.2` is a subset of enterprise security policies `A.5.1`). |
| `superset` | `superset-of` | Source control is broader than and encompasses the target control. When queried in reverse, `subset` automatically inverts to `superset`. |
| `intersects` | `intersects-with` | Source and target overlap meaningfully (allowing shared evidence), but each also includes unique requirements not covered by the other. |
| `related` | `related-to` | Source and target support or reinforce each other operationally without direct set containment. Also used conservatively for official NIST CSF 2.0 Reference Tool informative references, which do not publish per-pair set-theory labels in the Reference Tool workbook. |

### Keeping labels and rationales consistent

For author-judgement mappings, the rationale is worded to match the relationship label:

- `subset` rationales describe the source control as a specialized subset, specialized part, or component of the target.
- `intersects` rationales describe overlap, where each control also covers matters the other does not.
- `related` rationales describe support, dependency, or complementarity without claiming overlap or containment.
- `equivalent` rationales describe controls that directly match in outcome.

A review pass reconciled rationales that used wording from a different relationship (for example, a `subset` whose rationale said the source "mirrors and extends" the target). One label was changed: ISO 42001 `A.10.4` → ISO 27001 `A.5.14` moved from `related` to `intersects`, because its rationale describes a partial overlap. `tests/test_data_integrity.py` checks for the wording patterns that were reconciled.

### NIST reference label variant

Each official mapping in `iso27001_to_nist_csf2.yaml` records `nist_reference_label`, the label the NIST CSF 2.0 Reference Tool used for the ISO/IEC 27001:2022 reference: `Annex A Controls` (208 pairs), `Control` (57 pairs), or `Annex A Controls+Control` (36 pairs, listed under both labels). The label does not change the pair itself. It is exported in the CSV (`nist_reference_label` column) and in the OSCAL export (namespaced `nist-reference-label` property), and `isomap validate` checks that every official mapping has one and that judgement mappings do not.

In the OSCAL export, `related` is emitted as `related-to`. Because `related-to` is not one of the relationship values defined by the OSCAL Control Mapping Model (`equivalent-to`, `equal-to`, `subset-of`, `superset-of`, `intersects-with`, `no-relationship`), it is qualified with the project namespace `https://github.com/salilkyadav/iso27001-42001-crosswalk/ns`. Custom properties in the export (`confidence`, `provenance`, `source-citation`, `shared-evidence`, `crosswalk-id`, `mapping-method`) carry the same namespace.

## Confidence Levels

- **`high`**: Clear, direct alignment supported by official NIST informative references or unambiguous control scope overlap.
- **`medium`**: Defensible overlap where implementation depends on organizational scope (e.g., cloud hosting, DPIA integration, or shared telemetry).
- **`low`**: Partial or indirect relationship included for awareness; auditors should verify scope carefully.

## Provenance Rules

Every single mapping record declares its `provenance` and `source_citation`:

1. **`nist_olir_official`** (301 mappings in `iso27001_to_nist_csf2.yaml`):
   - Extracted verbatim from the official NIST CSF 2.0 Reference Tool download (`https://csrc.nist.gov/extensions/nudp/services/json/csf/download?olirids=all`, accessed 2026-12-30).
   - Covers all 93/93 ISO/IEC 27001:2022 Annex A controls.
2. **`author_judgement`** (159 mappings across `iso42001_to_iso27001.yaml`, `iso42001_to_nist_airmf.yaml`, and `iso42001_to_nist_csf2.yaml`):
   - Authored by Salil Kumar Yadav (`salilkyadav`) based on practitioner experience running integrated ISMS and AIMS programs.
   - Where no defensible counterpart exists, controls are **intentionally left unmapped** so gap analysis surfaces genuine governance deltas (for example, ISO 42001 `A.5.5`, `A.7.4`, `A.8.2`, `A.9.3`, and `A.9.4` have no ISO 27001:2022 Annex A counterpart).
