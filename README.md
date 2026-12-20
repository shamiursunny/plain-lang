# Plain

**A readable, Python-powered language for data work, financial analysis and automation.**

**Current version: 1.11.0**

Plain is a small domain-specific programming language (DSL) with its own `.plain` syntax and interpreter. It is designed to make common data and business workflows readable, repeatable and easier to maintain.

```plain
load customers from "customers.csv"
set email of customers to lower(trim(email))
unique customers by email
keep customers where country = "USA"
save customers to "customers_clean.xlsx"
```

Plain runs on Python 3.8 or newer. The core interpreter uses the Python standard library; optional validation scripts and external AI services have their own requirements.

## What's new in 1.11.0

- **Big files:** `chunks()` processes CSV and JSON Lines files in pieces; `ingest()` copies files into SQLite in a transaction; `export_query()` streams query results to CSV or JSON Lines.
- **Resource guard:** `--max-load-rows` can stop a normal in-memory load before it exceeds the configured row limit.
- **Organisation policy:** `--policy` or `PLAIN_POLICY` can enforce stricter safe modes, approved network hosts, denied functions, AI-call limits, memory/time/row limits and mandatory audit logging.
- **Audit trail:** `--audit-log` writes hash-chained JSON Lines events and `plain --verify-audit FILE` checks whether the recorded chain has changed.
- **Metrics and diagnostics:** `--metrics-file` writes JSON or Prometheus text metrics; `plain --doctor` reports a basic environment and configuration health check.
- **Mounted secrets:** `secret()` can read configured secret files for container deployments.

These additions are documented in `docs/BIG_DATA.md`, `docs/POLICY.md`, `docs/AUDIT.md` and `ENTERPRISE.md`. See `CHANGELOG.md` for the complete release history.

## What Plain is and is not

Plain is an interpreter-based DSL implemented in Python. It is not a native-code compiler, a replacement for Python, or a distributed data-processing engine. Its statistical and machine-learning functions are lightweight Python implementations, not neural-network training or GPU acceleration.

Plain's optional AI integrations call a provider or endpoint selected by the operator. They are not enabled merely by installing Plain. Provider terms, data handling and model quality remain separate considerations.

## Main capabilities

| Area | Included functionality |
|---|---|
| Language | `.plain` programs, variables, expressions, control flow and built-in functions |
| Data | CSV, JSON, JSON Lines, Excel and SQLite workflows; cleaning, filtering, grouping, joining and sorting |
| Big data | Chunked CSV/JSONL processing, transactional SQLite ingestion and streamed query export |
| Finance | Variance analysis, forecasting, valuation, loans, options and risk measures |
| Statistics and ML | Statistical functions and lightweight regression, classification, tree, forest, nearest-neighbour and clustering models |
| Automation | Scheduling, timeouts, locking, logging, alerts and webhook-oriented workflows |
| Optional AI | Text classification, extraction, embeddings and document question-answering integrations |
| Enterprise controls | Policy files, audit logs, metrics, health diagnostics and mounted secrets |
| Developer tooling | CLI, examples, tests, VS Code syntax contribution, Dockerfile and GitHub Actions workflows |

## Quick start

### Requirements

- Python 3.8 or newer.
- No third-party package is required for the core interpreter.
- Excel `.xlsx` support uses the optional `openpyxl` package where required by the workflow.
- Optional reference-validation scripts require packages such as NumPy, SciPy, pandas and scikit-learn.
- Optional AI functions require a configured provider or local endpoint.

### Run from source

```bash
git clone https://github.com/shamiursunny/plain-lang.git
cd plain-lang
python plain.py examples/hello.plain
```

### Install the `plain` command

```bash
python -m pip install .
plain --version
plain examples/hello.plain
```

## A first program

Save this as `hello.plain`:

```plain
show "Hello from Plain"
```

Run it:

```bash
plain hello.plain
```

The language grammar and supported expressions are documented in `LANGUAGE.md`. Complete examples and fixture data are in `examples/`.

## Command-line reference

```text
plain program.plain [options]
```

| Option | Purpose |
|---|---|
| `--version` / `--help` | Show version / help |
| `--check` | Check a program without running its workflow |
| `--test` | Run in test mode; sending and alerting actions are simulated |
| `--every MINUTES` | Repeat a job at the specified interval |
| `--timeout SECONDS` | Set a maximum run time |
| `--sandbox` | Restrict supported file access to the job folder |
| `--offline` | Disable the interpreter's supported network operations |
| `--read-only` | Disable supported file-saving operations |
| `--memory MB` | Set a memory limit where supported by the operating system |
| `--ai-limit N` | Limit AI calls for a run; zero disables them |
| `--ai-redact` | Mask selected patterns before the user prompt is sent to a model; this is not anonymisation |
| `--max-load-rows N` | Refuse an in-memory load above the configured row count |
| `--policy FILE` | Apply organisation policy rules that can only tighten controls |
| `--audit-log FILE` | Write a hash-chained JSON Lines audit record |
| `--metrics-file FILE` | Write JSON or Prometheus-format run metrics |
| `--env-file PATH` | Load environment variables from a local file |
| `--ping URL` | Notify a monitoring endpoint when a job finishes |
| `plain --doctor` | Print a basic environment and configuration health report |
| `plain --verify-audit FILE` | Verify the hash chain in an audit log |

See `OPERATIONS.md` for run behaviour, exit codes and deployment guidance.

## Documentation

- `LANGUAGE.md` — syntax and language reference.
- `FINANCE.md` — financial and quantitative functions.
- `DATA_SCIENCE.md` — statistics, machine learning and data workflows.
- `AI_ENGINEERING.md` — optional AI integrations, provider configuration and guardrails.
- `OPERATIONS.md` — deployment and unattended-job runbook.
- `docs/BIG_DATA.md` — chunking, ingestion and streamed export.
- `docs/POLICY.md` — organisation policy configuration.
- `docs/AUDIT.md` — audit event fields, verification and limitations.
- `docs/THREAT_MODEL.md` — security assets, threats and residual risks.
- `ENTERPRISE.md` — enterprise features and explicit limitations.
- `SECURITY.md` — vulnerability reporting, privacy and security boundaries.
- `REGULATORY_READINESS.md` — selected international legal and regulatory readiness review.
- `ACCURACY.md` — validation methodology, results and tolerance notes.
- `CHALLENGES.md` — adversarial and edge-case challenge notes.
- `COMPARISON.md` — documented comparison with other tools.
- `SUPPORT.md`, `GOVERNANCE.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md` — project policies.
- `CHANGELOG.md` and `RELEASING.md` — release history and release procedure.

## Testing and evidence

Run the unit tests:

```bash
python -m unittest discover -s tests -v
```

Additional checks:

```bash
python tests/validate_against_scipy.py
python tests/validate_ml_stats.py
python tests/accuracy_audit.py
python tests/challenge_suite.py
python tests/challenge_suite_2.py
python tests/challenge_suite_3.py
```

The 1.11.0 audit run recorded 197 passing unit tests when run by test class, and 201 passing checks across the three challenge suites (90 + 90 + 21). The 6,244-case reference audit uses a documented `2e-6` relative tolerance for `rolling_std`; two smaller differences were also present on the 1.9.0 baseline. These results are evidence for the tested cases, not a guarantee of correctness for every input or environment. The AI chaos suite and live-provider checks are separate; consult their actual run results rather than assuming they passed.

GitHub Actions workflow definitions do not by themselves prove a platform has passed. Check the recorded run results for each release.

## Security and responsible use

Review `SECURITY.md`, `OPERATIONS.md` and `docs/THREAT_MODEL.md` before running jobs on important data. Use `--check`, then `--test`, then a copy of real data. Keep credentials out of source control. Use operating-system permissions and containers for stronger isolation; interpreter safe modes are risk-reduction controls, not a complete OS security boundary.

AI redaction is pattern-based, not anonymisation. It does not detect every personal or confidential fact, and the current implementation does not redact a custom `ask_model` system message. The local AI answer cache has no time-based expiry. Review `SECURITY.md` before sending data to an external model provider.

## Regulatory readiness

Plain records selected legal frameworks and maps them to evidenced product controls and open gaps in `REGULATORY_READINESS.md`. Applicability depends on distribution, jurisdiction, the organisation's role, the data processed and the actual use case. The document is a technical screening record, not legal advice or a conformity assessment. Plain does not claim to be certified or universally compliant with privacy, AI, cybersecurity or product-liability laws.

## Author, ownership and proprietary rights

**Owner and copyright holder:** Shamiur Rashid Sunny
**Created by:** Shamiur Rashid Sunny
**Official website:** https://shamiur.com
**Repository:** https://github.com/shamiursunny/plain-lang

Copyright © 2026 Shamiur Rashid Sunny. All rights reserved. Plain Language, its syntax, interpreter (`plain.py`), documentation and associated architecture are proprietary intellectual property. The licence remains **Proprietary, All Rights Reserved**. Unauthorized commercial redistribution, rebranding or derivative licensing without explicit written permission from the author is prohibited. `LICENSE` is authoritative and unchanged.
