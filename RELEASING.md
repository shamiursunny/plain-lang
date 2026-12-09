# Releasing

This project currently uses version 1.9.0. Do not create a release tag until the version, changelog, CI results and publishing configuration have been checked.

## Before a release

1. Update `__version__` in `plain.py` and `version` in `pyproject.toml` to the same version.
2. Add a dated or versioned entry to `CHANGELOG.md`. Describe only changes that are present in the code.
3. Run the complete test and validation workflow. The required checks are:
   - `python -m unittest discover -s tests -v`
   - `python plain.py examples/clean_customers.plain --check`
   - `python tests/accuracy_audit.py`
   - `python tests/challenge_suite.py`
   - `python tests/challenge_suite_2.py`
   - `python tests/challenge_suite_3.py`
   - `python tests/ai_chaos_suite.py`
   - `python tests/validate_ml_stats.py`
   - Build the wheel and source distribution, then run `python -m twine check dist/*`.
4. Confirm the `tests` workflow is successful on its supported Linux, Windows and macOS matrix. Resolve failures; do not treat cancelled jobs as passed.
5. Confirm the release workflow's PyPI trusted-publishing configuration is set up for this repository and workflow. Never add a PyPI token to source control.
6. Confirm the tag matches both package and interpreter versions.

## Publishing

After all checks and configuration are verified:

```bash
git tag v1.9.1
git push origin v1.9.1
```

Replace `v1.9.1` with the actual version being released. The tag triggers `.github/workflows/release.yml`, which re-runs release validation, builds distributions, creates SHA-256 checksums for the GitHub release, publishes the distributions to PyPI using trusted publishing, and attaches release assets.

Do not push a tag merely to test the workflow: a successful tag run can publish publicly.

## Versioning

- Patch (for example, 1.9.1): backward-compatible bug fixes and documentation corrections.
- Minor (for example, 1.10.0): backward-compatible new functionality.
- Major (for example, 2.0.0): only when existing programs must change incompatibly.

A release is not complete until the GitHub release assets and the package registry entry have been checked manually.
