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
- Reconciled author-judgement rationales whose wording did not match their relationship label (14 rationales reworded). ISO 42001 A.10.4 → ISO 27001 A.5.14 changed from `related` to `intersects`, matching its rationale's description of a partial overlap.
- Reworded remaining topic labels that contained or closely echoed official ISO control titles: ISO 27001 A.5.7, A.5.37, A.6.8, A.7.10, A.8.9, A.8.25, A.8.28 and ISO 42001 A.6.2.4, plus the OLIR rationales that quote those labels. Also reworded ISO 27001 summaries (A.6.4, A.7.10, A.7.11, A.8.4, A.8.28), the ISO 42001 A.9.3 summary, and rationales or evidence names that quoted an official title phrase.
- `isomap lookup` now reports an unknown `--framework` or `--target` value with a short error and exit code 2, instead of "No control found".

### Added
- The `isomap soa` Statement of Applicability starter now begins with a document-control header block (scope, ISMS/AIMS standard editions, SoA version, owner, prepared/reviewed/approved by, approval and review dates) and adds `Reason Control Is Necessary`, `Evidence Reference`, and `Last Reviewed` columns, covering the content ISO/IEC 27001 clause 6.1.3 d) expects. `--no-header` emits only the control register.
- `isomap gaps --from 27001 --to 42001` explains that an ISO 27001 control with no ISO 42001 counterpart is not a gap in the AIMS (text output and JSON `note` field).
- Official NIST OLIR mappings record `nist_reference_label` (`Annex A Controls`, `Control`, or both), carried into the CSV and OSCAL exports and checked by `isomap validate`.
- CI job `oscal-validation` downloads pinned oscal-cli 3.2.0 (SHA-256 verified) and validates the combined OSCAL export and all four single-crosswalk exports.

### Changed
- `pyproject.toml` declares the license as the SPDX expression `Apache-2.0`, and the package description notes that mapping data under `data/` is CC-BY-4.0.
