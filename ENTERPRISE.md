# Plain in the enterprise

This page maps what an organisation usually asks for to what Plain provides. It describes features. **It is not a certification, and Plain has had no outside security audit.** Use it to plan your own review.

| Requirement | What Plain gives you | Where |
|---|---|---|
| Handles large data | Streaming (`chunks`), database copy (`ingest`), streamed export (`export_query`), memory and row limits | `docs/BIG_DATA.md` |
| Central rules | Policy files that can only tighten: sandbox, offline, approved web hosts, forbidden functions, limits, mandatory audit | `docs/POLICY.md` |
| Audit trail | Hash-chained JSON-lines log of every file, web host and AI call count, with a verify command | `docs/AUDIT.md` |
| Monitoring | JSON or Prometheus metrics files, JSON logs, heartbeat pings, alerts, exit codes | `OPERATIONS.md` |
| Secrets | Environment, `--env-file`, mounted secret files (Docker and Kubernetes); never in logs or alerts | `SECURITY.md` |
| Data protection | No telemetry, audit logs designed not to record data values or prompts, partial pattern redaction before AI, sandbox and offline mode | `SECURITY.md` |
| Reliability | Atomic file writes, all-or-nothing database copies, locks, retries, resume after failure, time and memory limits | `OPERATIONS.md` |
| Supply chain | Single-file core interpreter with no third-party runtime dependencies, application SBOM (`sbom.cdx.json`), checksums, CodeQL and provenance workflow definitions | `.github/workflows/` |
| Change control | 1.x compatibility promise, changelog, support policy, upgrade guide | `SUPPORT.md`, `RELEASING.md` |
| Supportability | `plain --doctor`, runbook, issue templates | `OPERATIONS.md` |
| Quality evidence | 197 unit tests, 201 challenge checks, 6,244 reference comparisons under the documented `rolling_std` tolerance, fuzzing and separate AI-chaos tests | `CHALLENGES.md`, `ACCURACY.md` |

## A typical deployment
1. Package: the `Dockerfile` (non-root user) or `pip install .`, with the SHA-256 checksum and SBOM from the release.
2. Policy: one read-only `policy.json` owned by administrators, set with `PLAIN_POLICY`.
3. Run: a scheduler (cron, Kubernetes CronJob, Airflow, Task Scheduler) starts `plain job.plain --timeout ... --metrics-file ... --ping ...`.
4. Observe: audit log shipped to your log platform, metrics file scraped by Prometheus (node exporter textfile collector), alerts to your chat tool, heartbeat monitor for jobs that never start.
5. Review: `plain --verify-audit` on a schedule, SBOM and advisories on each upgrade.

## Compliance notes (for your own assessment)

See `REGULATORY_READINESS.md` for selected jurisdictional laws, effective dates, applicability boundaries and open product gaps. It is a technical screening document, not a legal opinion or certification.
- **Access control and change tracking:** supported by policy files, the audit log and your repository history. Plain has no users or roles of its own.
- **Privacy (for example GDPR):** Plain processes the data supplied to jobs. Local logs, state files, model files and the AI answer cache can persist information and must be included in retention and access-control decisions. Audit logs are designed not to record data values or prompts, but can contain filenames, user and host metadata, row counts and event details. AI features send text to the provider you choose; decide whether that is allowed, use a local model, or turn AI off in the policy.
- **Retention and deletion:** yours to configure on the files, logs and the AI answer cache (`job.ai-cache.json` holds model answers).

## Not provided
Single sign-on or user management, a web console, a data catalogue, built-in connectors to PostgreSQL, MySQL, SQL Server, Snowflake or BigQuery, Parquet, parallel or distributed processing, a native-code engine, formal certifications, a commercial support contract, and any uptime promise. Several are on the roadmap in `ROADMAP.md`.
