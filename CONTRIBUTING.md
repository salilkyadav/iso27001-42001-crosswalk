# Contributing to iso27001-42001-crosswalk

Contributions from GRC, ISMS, AIMS, audit, and cybersecurity practitioners are warmly welcome.

## Strict Copyright Rule (ISO/IEC Standards)

ISO/IEC 27001:2022 and ISO/IEC 42001:2023 are copyrighted standards. **Never** copy or paste:
- Official ISO control titles verbatim
- Normative control statements, guidance text, or implementation notes from ISO/IEC publications

All ISO entries in `data/catalogs/` must contain only public control identifiers (e.g., `A.5.1`, `A.6.2.4`) paired with original paraphrased topic labels and summaries written in your own words. NIST CSF 2.0 and NIST AI RMF 1.0 are U.S. Government public-domain works and may be quoted with attribution.

## Proposing a Mapping Change

1. Open an issue using the **Mapping Correction / Proposal** template, or submit a pull request editing the relevant YAML file under `data/crosswalks/`.
2. Every mapping must include:
   - `relationship`: one of `equivalent`, `subset`, `superset`, `intersects`, `related` (see `docs/methodology.md`)
   - `confidence`: `high`, `medium`, or `low`
   - `provenance`: `nist_olir_official` (only when backed by an official NIST OLIR publication with citation) or `author_judgement`
   - `source_citation`: verifiable URL or attribution
   - `rationale`: concise, concrete justification explaining why the two controls relate
3. Run validation and tests locally before opening a PR:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
isomap validate
pytest -v
```

If you modify YAML files under `data/`, regenerate `docs/crosswalk-data.json` with:

```bash
python3 scripts/build_docs_data.py
```

## Licensing of Contributions

- Code contributions (under `src/`, `tests/`, `scripts/`, `docs/`) are licensed under **Apache-2.0**.
- Data contributions (under `data/`) are licensed under **CC BY 4.0**.
