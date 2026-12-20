# Security

## Reporting a vulnerability

Please do not report security vulnerabilities in a public issue.

1. Open the repository's **Security** tab and use **Report a vulnerability** if private vulnerability reporting is enabled.
2. If that option is unavailable, contact the maintainer privately through the [maintainer's GitHub profile](https://github.com/shamiursunny) and request a private disclosure channel.

Include the Plain version (`plain --version`), affected environment, impact and a small reproducible example where safe. Do not include credentials, private customer data or other secrets.

## What Plain protects, and what it does not

A Plain program is code. **Only run programs you trust**, as you would any script.

Built in:
- No telemetry and no Plain-hosted AI service. Data leaves the local process only through supported operations such as `load` from a web address, `fetch`, `post`, `send`, `alert` and configured AI calls.
- Keys in web addresses and passwords in addresses are hidden from messages, logs and alerts.
- A key sent with `with "..."` is not forwarded to another site after a redirect.
- Downloads over 100 MB and text files over 50 MB are refused. Excel files with unsafe XML are refused.
- SQLite files are opened read-only when loading. The supported `sql()` interface restricts queries to read-only forms.
- Text beginning with `=` or `@` is defused in CSV output to reduce spreadsheet-formula injection risk.
- Files are written completely before replacing the old file. A lock prevents two copies of the same job from running together.

## Safe modes and enterprise policy

Safe-mode options include `--sandbox`, `--offline`, `--read-only`, `--memory` and `--timeout`. A policy file (`--policy` or `PLAIN_POLICY`) can make selected controls stricter, including approved network hosts, forbidden functions, AI-call limits, memory/time/row limits and mandatory audit logging. See `docs/POLICY.md`.

These controls reduce risk; they are not a complete operating-system sandbox. A program can still do what the OS account permits. Use a container or virtual machine and a least-privilege account for untrusted jobs. A policy file must be protected so the job cannot modify it.

## AI and privacy data handling

AI features are optional. When `PLAIN_AI_PROVIDER` is configured and an AI function is used, the configured provider or endpoint receives the request content needed for that function. This may include text derived from the user's files or tables. Review the provider's privacy notice, retention policy, training terms, subprocessors, processing locations and contract before sending personal, confidential or regulated data.

- Use a properly assessed local or organisation-controlled endpoint where appropriate. A local endpoint still needs access controls, patching and operational security.
- `redact()` and `--ai-redact` use pattern matching. They do not detect every name, address, identifier or confidential fact and are **not anonymisation**.
- In the current implementation, `--ai-redact` is applied to the user prompt; a custom system message supplied to `ask_model(prompt, system)` is not covered by that redaction step. Do not rely on redaction as a complete disclosure-prevention control.
- Free-text model answers are untrusted. Structured functions validate selected outputs, but validation does not guarantee correctness. The validated functions do not make free-text `ask_model` output safe to use as file names, SQL or commands.
- The local `.ai-cache.json` file can contain model answers. It is limited by entry count but has no time-based expiry. Protect it with OS permissions, include it in retention decisions and delete it when no longer required.
- Public free AI services may log submitted content. Use synthetic data unless the service and data use have been assessed and approved.

Text in data can attempt prompt injection. Structured functions apply validation, but no prompt-injection defence is perfect.

## Audit logs and metrics

The optional audit log records event metadata such as sequence number, timestamp, job, user, host, Plain/Python version, program hash, file paths as recorded by the job, row counts, web host names and AI call counts. It is designed not to record data values, prompts, URL query strings, passwords or keys. File names, user names and host names can themselves be sensitive metadata and must be protected.

The audit chain is **tamper-evident, not tamper-proof**. An actor able to rewrite the entire log can recompute the hashes. Export it to separately controlled append-only or write-once storage and periodically preserve the last hash separately. See `docs/AUDIT.md`.

Metrics may reveal operational patterns and should also be protected.

## Your responsibilities

- Keep secrets in environment variables, protected mounted secret files or an `--env-file` that is not in version control.
- Limit what the account running a job can read and write.
- Protect policy files, audit logs, metrics, caches, state files and model files.
- Review external endpoints and data-transfer terms before enabling network or AI features.
- Validate outputs before using them for financial, employment, healthcare, credit, insurance, public-sector or other consequential decisions.
- Keep Python, the operating system and deployment environment patched.

## Supported versions and product security lifecycle

Security fixes are intended for the latest 1.x release. The project does not currently promise a fixed vulnerability-response SLA, a commercial support contract or an independently audited security certification. Check `SUPPORT.md` and the current release notes for the supported release line.

The repository includes CI and security-workflow definitions, but a workflow file is not proof that the workflow has completed successfully. Review actual GitHub Actions results for the relevant commit.

## Scope and claims

The existence of a control or test does not establish that Plain is secure against every threat. Interpreter safe modes are not a substitute for OS-level isolation; pattern redaction is not anonymisation; model-output validation does not make model output inherently trustworthy; and a local AI endpoint is not automatically secure. Organisations remain responsible for their environment, access controls, data governance and deployment decisions.
