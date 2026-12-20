# Releasing

Do not create a release tag until the source, version, licence metadata, SBOM, documentation, test evidence, package build and publishing configuration have been checked. A `v*` tag can trigger public distribution.

## Before a release

1. Set `__version__` in `plain.py` and `version` in `pyproject.toml` to the same value.
2. Add a changelog entry describing only changes present in the source.
3. Confirm that `LICENSE` is the authoritative proprietary licence and that `pyproject.toml`, the wheel metadata and SBOM do not identify Plain as MIT or another open-source licence.
4. Run the unit suite: `python -m unittest discover -s tests -v`.
5. Run the documented example check: `python plain.py examples/clean_customers.plain --check`.
6. Run reference and challenge checks:
   - `python tests/accuracy_audit.py`
   - `python tests/challenge_suite.py`
   - `python tests/challenge_suite_2.py`
   - `python tests/challenge_suite_3.py`
   - `python tests/validate_against_scipy.py`
   - `python tests/validate_ml_stats.py`
   - `python tests/ai_chaos_suite.py`
7. Generate the SBOM with `python tools/make_sbom.py` and inspect its version, source hash, licence designation and stated scope.
8. Build distributions and validate them:
   - `python -m build`
   - `python -m twine check dist/*`
9. Confirm the GitHub Actions test, package, security and release workflows have actually completed. Do not treat cancelled or skipped jobs as passed.
10. Confirm PyPI trusted publishing is configured for the repository and workflow. Never commit a PyPI token.
11. Check the Git tag matches both interpreter and package versions. Verify release assets and checksums after publication.

Some validation checks have known tolerance and environment limits. Record exact results and known exceptions rather than changing runtime behaviour simply to make a dashboard green. The `rolling_std` comparison in `accuracy_audit.py` uses a `2e-6` relative tolerance because two small differences were reproduced on the 1.9.0 baseline; this changes the audit tolerance only, not the runtime calculation.

## Publishing

The `v*` tag triggers `.github/workflows/release.yml`. The workflow validates versions and tests, builds distributions, checks packages, creates checksums, creates a GitHub release and publishes to PyPI using trusted publishing. Do not push a tag merely to test the workflow.

After the release, verify the GitHub release assets, SHA-256 checksums, PyPI version and package metadata manually.

## Versioning

- Patch (for example, 1.11.1): backward-compatible bug fixes and documentation corrections.
- Minor (for example, 1.12.0): backward-compatible new functionality.
- Major (for example, 2.0.0): only when existing programs must change incompatibly.
