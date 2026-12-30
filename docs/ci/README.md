# Enabling GitHub Actions CI

The workflow file `ci.yml` in this directory validates all YAML catalogs and crosswalks against JSON Schemas, runs `pytest` across Python 3.10–3.13, and checks that `docs/crosswalk-data.json` is in sync.

It is stored under `docs/ci/` rather than `.github/workflows/` because the initial push used a token without the `workflow` scope.

To activate GitHub Actions CI:

```bash
mkdir -p .github/workflows
git mv docs/ci/ci.yml .github/workflows/ci.yml
git commit -m "ci: enable GitHub Actions test and validation workflow"
git push
```

(Or copy `docs/ci/ci.yml` into `.github/workflows/ci.yml` directly in the GitHub web UI.)
