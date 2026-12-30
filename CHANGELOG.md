# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-30

### Added
- Copyright-safe YAML catalogs with JSON Schema (`schemas/catalog.schema.json`):
  - All 93 ISO/IEC 27001:2022 Annex A control IDs with original paraphrased summaries.
  - All 38 ISO/IEC 42001:2023 Annex A control IDs with original paraphrased summaries.
  - All 106 active NIST CSF 2.0 Core subcategories (public domain).
  - All 72 NIST AI RMF 1.0 Core subcategories (public domain).
- Four structured crosswalks with JSON Schema (`schemas/crosswalk.schema.json`):
  - `iso27001_to_nist_csf2`: 301 official NIST OLIR informative references covering 93/93 ISO 27001:2022 Annex A controls.
  - `iso42001_to_iso27001`: 51 author-judgement mappings covering 33/38 ISO 42001:2023 Annex A controls (surfacing 5 genuine AI-specific gaps).
  - `iso42001_to_nist_airmf`: 84 author-judgement mappings covering 38/38 ISO 42001:2023 Annex A controls.
  - `iso42001_to_nist_csf2`: 24 author-judgement mappings for unified cyber + AI governance.
- Pip-installable `isomap` Python CLI with `lookup`, `gaps`, `stats`, `export` (CSV, Markdown, OSCAL Control Mapping Model JSON), `soa` (combined Statement of Applicability starter CSV), and `validate`.
- Static HTML crosswalk explorer under `docs/index.html` for GitHub Pages.
- Full pytest suite covering schema validation, referential integrity, bidirectional queries, gap analysis, and exporters.

## [Unreleased]

### Fixed
- OSCAL export now validates with NIST oscal-cli: `relationship-description` renamed to `mapping-description`, a single mapping is emitted as an object, custom properties carry a namespace, the custom `related-to` relationship is namespaced, and `oscal-version` is 1.2.3.
- Corrected the ISO/IEC 42001:2023 A.9.3 and A.9.4 paraphrases, which described each other's controls, and re-mapped both to the NIST AI RMF accordingly (84 mappings; 460 in total).
- Replaced topic labels that repeated official ISO control titles verbatim or nearly verbatim (ISO 27001 A.6.6, A.8.11, A.8.26; ISO 42001 A.7.6).
- Broadened the ISO 42001 A.8.5 paraphrase from regulatory disclosures to obligations to inform interested parties, and the A.6.2.7 topic from user-facing to interested-party technical documentation.
- `isomap gaps` and `isomap export` now report unknown framework or crosswalk names with a short error instead of a traceback.
