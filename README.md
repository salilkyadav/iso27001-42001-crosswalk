# ISO/IEC 27001:2022 & ISO/IEC 42001:2023 Open Crosswalk (`isomap`)

An open, copyright-safe control crosswalk and Python CLI mapping **ISO/IEC 27001:2022 Annex A** (all 93 controls) and **ISO/IEC 42001:2023 Annex A** (all 38 controls) to each other, to **NIST CSF 2.0** (106 subcategories), and to **NIST AI RMF 1.0** (72 subcategories).

Built for GRC, ISMS, and AI-governance practitioners running **integrated ISMS + AIMS programs** who want to:
- **Reuse audit evidence** across ISO 27001 and ISO 42001 instead of running duplicate assessments.
- **Surface genuine AI-specific gaps** (controls in ISO 42001 that ISO 27001 does not cover, such as societal impact, dataset bias/quality, user transparency notices, responsible-use objectives, and intended-use conformance).
- **Generate a combined Statement of Applicability (SoA) starter CSV** with a document-control header (scope, standard editions, SoA version, owner, review and approval, dates) and a control register pre-populated with crosswalked controls, NIST references, and suggested shared evidence.
- **Export machine-readable crosswalks** to CSV, Markdown, and **OSCAL Control Mapping Model JSON** (`mapping-collection`).

---

## Coverage & Provenance

Every mapping declares its **relationship type** (`equivalent`, `subset`, `superset`, `intersects`, `related` — aligned with NIST OLIR and the OSCAL Control Mapping Model), **confidence level**, **rationale**, and **provenance**:

| Crosswalk | Mappings | Source Coverage | Target Coverage | Provenance |
| --- | ---: | ---: | ---: | --- |
| `iso27001_to_nist_csf2` | 301 | **93 / 93 (100.0%)** | 99 / 106 (93.4%) | **Official NIST OLIR** (NIST CSF 2.0 Reference Tool) |
| `iso42001_to_iso27001` | 51 | **33 / 38 (86.8%)** | 38 / 93 (40.9%) | Author judgement (5 genuine AI-only gaps left unmapped) |
| `iso42001_to_nist_airmf` | 84 | **38 / 38 (100.0%)** | 56 / 72 (77.8%) | Author judgement (maps to public-domain NIST AI 100-1) |
| `iso42001_to_nist_csf2` | 24 | **23 / 38 (60.5%)** | 21 / 106 (19.8%) | Author judgement (unified cyber + AI governance) |
| **Total** | **460** | **309 controls across 4 catalogs** | — | **301 official NIST OLIR + 159 author judgement** |

See [`docs/methodology.md`](docs/methodology.md) for relationship semantics, confidence criteria, and provenance rules.

---

## Quick Start

Requires Python 3.10+.

```bash
git clone https://github.com/salilkyadav/iso27001-42001-crosswalk.git
cd iso27001-42001-crosswalk
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Look up a control (bidirectional)

```bash
isomap lookup A.6.2.4 --framework 42001
```

Sample output:

```text
ISO/IEC 42001:2023 Annex A — A.6.2.4 (AI Life Cycle)
  Topic:   Model testing against quality and safety criteria
  Summary: Define and execute testing, evaluation, verification, and validation checks against quality and safety criteria.
  Mappings (7):
    -> [iso27001_2022] A.8.29 (intersects | high | Author judgement)
       Topic: Pre-release security testing
       Why:   AI verification and validation (TEVV) parallels pre-release security testing, adding model accuracy, robustness, and bias checks.
       Reuse: Pre-release security + AI TEVV test sign-off report
    -> [nist_ai_rmf_1_0] MEASURE 1.1 (intersects | high | Author judgement)
       Topic: MEASURE 1 outcome
       Why:   AI verification and validation selects and applies appropriate risk and quality metrics.
       Reuse: TEVV metrics & test plan
    -> [nist_ai_rmf_1_0] MEASURE 2.1 (intersects | high | Author judgement)
       ...
```

> **Tip:** Some control IDs (such as `A.5.2` or `A.7.2`) exist in both ISO 27001:2022 and ISO 42001:2023. Omit `--framework` to inspect both side by side, or pass `--framework 27001` / `--framework 42001`.

### Find gaps between standards

```bash
isomap gaps --from 42001 --to 27001
```

Sample output:

```text
Gap Analysis: iso42001_2023 -> iso27001_2022 (33/38 mapped, 86.8% coverage)
Unmapped controls (5):
  - A.5.5 [AI Impact Assessment] Broader societal impact evaluation: Evaluate systemic, environmental, economic, or democratic effects an AI system could have on society.
  - A.7.4 [Data for AI] AI dataset quality standards: Define and verify data accuracy, completeness, representativeness, and bias checks for AI datasets.
  - A.8.2 [Stakeholder Information] Transparency notices for AI users: Provide affected users and stakeholders with accessible information about AI system purpose and limitations.
  - A.9.3 [Use of AI] Documented goals for responsible AI use: Identify and document the organization's goals for using AI responsibly, and put measures in place to achieve them.
  - A.9.4 [Use of AI] Operation in line with documented intended use: Ensure AI systems are deployed and operated according to their intended uses and accompanying documentation, including any required human oversight.
```

### Export crosswalks & generate a combined SoA starter

```bash
# Export all crosswalks to CSV or Markdown
isomap export --format csv -o crosswalks.csv
isomap export --format markdown --crosswalk iso42001_to_iso27001 -o iso-crosswalk.md

# Export OSCAL Control Mapping Model JSON (mapping-collection)
isomap export --format oscal --crosswalk iso42001_to_iso27001 -o iso42001-to-27001.oscal.json

# Generate a combined ISMS + AIMS Statement of Applicability starter CSV
# (document-control header block, then 131 control rows; add --no-header for the register only)
isomap soa -o combined-soa-starter.csv

# Validate all YAML files against JSON Schemas and referential integrity rules
isomap validate
```

### Statement of Applicability starter

`isomap soa` writes a CSV that opens with a document-control header block, followed by a blank line and the control register:

- **Header block** (`Field,Value` rows): document title and ID, SoA version, document status, organization, ISMS scope, AIMS scope, the ISMS and AIMS standard editions (ISO/IEC 27001:2022 and ISO/IEC 42001:2023), risk assessment reference, document owner, prepared/reviewed/approved by, approval date, effective date, next review date, and classification. Fields to fill in are marked `[Complete: ...]`.
- **Control register**: one row for each of the 93 ISO/IEC 27001:2022 and 38 ISO/IEC 42001:2023 Annex A controls, with columns for applicability, **Reason Control Is Necessary** (risk assessment, legal or regulatory requirement, contractual obligation, or business requirement), inclusion/exclusion justification, implementation status, control owner, evidence reference, crosswalked ISO counterparts, NIST CSF 2.0 and AI RMF references, suggested shared evidence, last reviewed date, and audit notes.

Together these cover what ISO/IEC 27001 clause 6.1.3 d) expects a Statement of Applicability to record: the necessary controls, the justification for including them, whether they are implemented, and the justification for excluding any Annex A control. It is a starter: complete every `[Complete: ...]` field and every `TBD`, and have the SoA reviewed and approved before an audit. Use `--no-header` if you want only the register, for example to import it into another tool.

### Reverse gap list (ISO 27001 → ISO 42001)

`isomap gaps --from 27001 --to 42001` lists the ISO 27001 controls that have no ISO 42001 counterpart in the crosswalk. The output (and the JSON `note` field) explains that such a control is **not** a gap in the AIMS: the ISO 42001 crosswalk only links the ISO 27001 controls that overlap with AI management. The AI-specific gaps are the ISO 42001 controls listed by `isomap gaps --from 42001 --to 27001`.

### Validating OSCAL exports

The OSCAL Control Mapping Model exports are checked with NIST oscal-cli 3.2.0 in CI (the `oscal-validation` job downloads the pinned release from Maven Central and verifies its SHA-256). To run the same check locally:

```bash
isomap export --format oscal -o all.oscal.json
oscal-cli validate all.oscal.json
```

`related` is exported as `related-to` qualified with the project namespace `https://github.com/salilkyadav/iso27001-42001-crosswalk/ns`, because `related-to` is not one of the relationship values defined by the OSCAL Control Mapping Model. See [`docs/methodology.md`](docs/methodology.md).

### Interactive Static Viewer (GitHub Pages)

A zero-dependency interactive explorer lives at [`docs/index.html`](docs/index.html). Enable GitHub Pages on the `/docs` folder (or serve `docs/` locally with `python3 -m http.server -d docs`) to search, filter, and inspect gaps in the browser.

---

## Repository Layout

```text
├── data/
│   ├── catalogs/                  # YAML catalogs (ISO 27001, ISO 42001, NIST CSF 2.0, NIST AI RMF 1.0)
│   └── crosswalks/                # YAML crosswalks with provenance, rationale & shared evidence
├── schemas/                       # JSON Schema (Draft 2020-12) for catalogs and crosswalks
├── src/isomap/                    # Pip-installable Python CLI & library
├── tests/                         # Pytest suite (schema, integrity, queries, exporters, CLI)
├── docs/                          # Methodology, static GitHub Pages viewer, and generated viewer data
└── scripts/                       # Helper to regenerate docs/crosswalk-data.json from data/
```

---

## Copyright & Licensing

- **Code** (`src/`, `tests/`, `scripts/`, `docs/`): licensed under the **Apache License 2.0** (see [`LICENSE`](LICENSE)).
- **Mapping Data** (`data/`): licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)** (see [`DATA-LICENSE`](DATA-LICENSE)).
- **ISO/IEC Copyright Disclaimer**: ISO/IEC 27001:2022 and ISO/IEC 42001:2023 are copyrighted by ISO/IEC. This repository **never reproduces ISO control text or official ISO control titles verbatim**. It uses only public control identifiers paired with original practitioner-written paraphrased summaries. Users must obtain their own licensed copies of ISO/IEC 27001:2022 and ISO/IEC 42001:2023.
- **NIST Public Domain Notice**: NIST CSF 2.0, NIST OLIR informative references, and NIST AI RMF 1.0 (NIST AI 100-1) are U.S. Government works in the public domain (17 U.S.C. § 105). Official NIST CSF 2.0 informative references are sourced from the [NIST CSF 2.0 Reference Tool](https://www.nist.gov/cyberframework/informative-references).

---

## Related Projects

Part of an open-source GRC & security-engineering toolkit maintained by [Salil Kumar Yadav (@salilkyadav)](https://github.com/salilkyadav):

- [**oscal-starter-kit**](https://github.com/salilkyadav/oscal-starter-kit) — Practical OSCAL starter templates, validation workflows, and examples for compliance-as-code.
- [**nist-800-53-mapping-hub**](https://github.com/salilkyadav/nist-800-53-mapping-hub) — Hub-and-spoke control mappings centered on NIST SP 800-53 Rev 5.
- [**cbom-pqc-readiness**](https://github.com/salilkyadav/cbom-pqc-readiness) — Cryptography Bill of Materials (CBOM) and post-quantum cryptography readiness tooling.
