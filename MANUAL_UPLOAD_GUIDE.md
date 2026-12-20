# Plain 1.11.0 — manual upload guide

This archive is a prepared source tree for review and manual upload. It is not a published release and does not create a Git tag or PyPI release.

## Before uploading

1. Keep a backup of the current GitHub repository.
2. Create a new branch from the current `main`, for example `plain-1.11.0-manual-review`.
3. Extract this ZIP on your computer. The archive contains the repository files at its root; do not upload the ZIP as a single file and do not create an extra nested `plain-lang-1.11.0/` directory inside the repository.
4. Upload the extracted files while preserving their folder structure, including `.github/`, `docs/`, `editors/`, `examples/`, `tests/` and `tools/`.
5. Review the changes on the branch before opening a pull request or merging.

## Checks after upload

Confirm these files agree on version `1.11.0`:

- `plain.py` (`__version__`)
- `pyproject.toml` (`project.version`)
- `sbom.cdx.json` (`metadata.component.version`)
- `README.md` and `CHANGELOG.md`

Confirm the proprietary licence remains unchanged in `LICENSE`, and that package metadata and the SBOM identify it as **Proprietary, All Rights Reserved**, not MIT.

Run the commands in `RELEASING.md` and inspect the actual GitHub Actions results. Do not treat cancelled, skipped or unrun jobs as passed. The local review did not complete `python -m build` or `twine check` because those packages were not installed in the review environment; a wheel was built with `pip wheel` and its metadata was inspected successfully.

## Important

- Do not push a release tag until the tests, package validation, publishing configuration and release assets have been checked.
- Do not change the `LICENSE` file or replace the proprietary licence with an open-source licence.
- `REGULATORY_READINESS.md` covers selected jurisdictions and is not an exhaustive worldwide legal opinion or a compliance certification.
- This package was prepared locally. No files have been committed, merged or published to GitHub by this review.
