# Threat model (summary)

**Assets:** data read and written by jobs, secrets, audit records, machines running jobs, and the reputation of reports produced.
**Actors:** careless authors, malicious or compromised programs, hostile text in data files, hostile web services or AI models, insiders, and supply-chain attackers.

| Threat | Mitigation | Remaining risk |
|---|---|---|
| A program reads or writes files it should not | `--sandbox`, policy, OS permissions | A program can do what the OS account permits; use containers or VMs for untrusted code |
| Data leaves the organisation | `--offline`, approved-host policy, denied functions, pattern redaction, audit of web hosts | Approved endpoints can still receive data; redaction is not anonymisation |
| Secrets leak into logs, messages or alerts | Keys in addresses and headers are hidden; use environment, mounted secret files or `--env-file` | A program can print a secret it can read |
| Hostile text in data (prompt injection, formula injection, log forging) | Structured AI output validation; `=`/`@` CSV defusing; control-character handling | Free-text AI answers remain untrusted; validation is not a complete prompt-injection defence |
| Hostile web service or model (large, slow or malformed replies) | Size, time and retry limits; redirects do not forward keys; validated structured replies | Denial of service remains possible when calling a service chosen by the operator |
| Resource exhaustion | `--timeout`, `--memory`, `--max-load-rows`, AI call limits and job locks | Limits are per job, not a machine-wide quota |
| Silent audit-log tampering | Hash-chained audit log and `--verify-audit` | Tamper-evident, not tamper-proof; protect and export logs separately |
| Supply-chain compromise | Standard-library runtime, application SBOM, checksums and security workflow definitions | SBOM scope excludes Python and OS components; workflow definitions need successful runs; Python and OS must be patched |
| Incorrect results | 197 unit tests, 201 challenge checks, reference comparisons and regression suites | Tests cover selected cases only; model outputs and all calculations are not guaranteed correct |

## Explicitly outside the protection boundary

Plain does not provide user accounts, SSO, role-based access control, a complete OS sandbox, encryption at rest, a hosted data catalogue, or compliance certification. The audit log does not prevent an administrator from rewriting the complete log. The AI cache has no time-based expiry. The `--ai-redact` option does not redact a custom `ask_model` system message and is not anonymisation.

The repository includes CodeQL, dependency-review and Scorecard workflow definitions. Their presence is not evidence that every check has run successfully. The CycloneDX file describes the Plain application and declared runtime dependencies; it is not a complete inventory of the host OS, Python interpreter or deployment image.

**No external security audit or legal conformity assessment is claimed.** Check `SECURITY.md`, `REGULATORY_READINESS.md` and `docs/AUDIT.md` before deployment.
