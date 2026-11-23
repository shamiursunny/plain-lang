# Releasing

1. Change the version in `plain.py` (`__version__`) and `pyproject.toml`. Add a `CHANGELOG.md` entry.
2. Run all tests and the three check scripts. All must pass.
3. Push. Wait for the `tests` workflow to pass on Linux, Windows and macOS.
4. Tag: `git tag v1.3.0 && git push --tags`. The `release` workflow builds the package and publishes it.
5. Publish the `SHA256SUMS` file with the release so people can verify the download.

Versioning: patch (1.3.1) for fixes, minor (1.4.0) for new functions and options, major (2.0.0) only if existing programs must change.
