# Support policy
- **Supported:** the latest release gets fixes and security patches. The previous minor release gets security fixes for 6 months after a new one ships.
- **Compatibility:** programs written for 1.x keep working on every later 1.x release. Names built in at 1.0 are reserved; newer names can be replaced by your own functions. Behaviour changes that alter results are listed under "Behaviour changes" in `CHANGELOG.md` and are rare.
- **Deprecation:** nothing is removed in 1.x. Anything slated for removal is announced for at least two minor releases before a 2.0.
- **Python:** 3.8 or newer (syntax-checked for 3.8; tested on the version listed in the release notes and by the test workflow on Linux, Windows and macOS).
- **How to get help:** run `plain --doctor`, read `OPERATIONS.md`, then open an issue with the doctor output and a small program that shows the problem (remove private data). Security problems go through `SECURITY.md`.
- **No SLA:** this is open-source software provided as is (see `LICENSE`).
