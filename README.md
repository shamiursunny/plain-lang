# Plain

**A readable, Python-powered language for data work, financial analysis and automation.**

Plain is a small domain-specific programming language (DSL) with its own `.plain` syntax and interpreter. It is designed to make common data and business workflows readable, repeatable and easier to maintain.

```plain
load customers from "customers.csv"
set email of customers to lower(trim(email))
unique customers by email
keep customers where country = "USA"
save customers to "customers_clean.xlsx"
```

Plain runs on Python 3.8 or newer. The interpreter is distributed as a single Python module, and the core runtime is designed to work without third-party packages.

> **Project status:** Version 1.10.0. This repository describes the implementation as it exists today; planned features are not presented as implemented capabilities.

## Contents

- [Why Plain](#why-plain)
- [Capabilities](#capabilities)
- [Quick start](#quick-start)
- [A first program](#a-first-program)
- [Command-line reference](#command-line-reference)
- [Examples and documentation](#examples-and-documentation)
- [Testing and validation](#testing-and-validation)
- [Architecture](#architecture)
- [Security and operational guidance](#security-and-operational-guidance)
- [Regulatory and responsible-use readiness](#regulatory-and-responsible-use-readiness)
- [Known limitations](#known-limitations)
- [Contributing](#contributing)
- [Author & Proprietary Rights](#author-ownership-proprietary-rights)

## Why Plain

Many routine data tasks involve a sequence of familiar operations: load a file, clean columns, filter rows, calculate values and save a report. Plain gives those operations a compact, readable syntax while retaining Python as its implementation runtime.

Plain is intended for:

- Analysts and operations teams automating repeatable data tasks.
- Finance professionals building forecasts, reconciliations and reports.
- Developers who want a readable language for small data workflows.
- Teams that need explicit checks, logs and safe test modes around routine jobs.

Plain is a domain-specific language, not a replacement for Python or a general-purpose systems language.

## Capabilities

The supplied 1.10.0 source includes the following areas:

| Area | Included functionality |
|---|---|
| Language runtime | `.plain` programs, interpreter, variables, expressions, control flow and built-in functions |
| Data handling | CSV, JSON, Excel and SQLite workflows; cleaning, filtering, sorting, grouping and joining |
| Finance | Variance analysis, forecasting, valuation, loan calculations, options and risk measures |
| Statistics and ML | Statistical functions and lightweight models, including regression, classification, trees, forests, nearest neighbours and clustering |
| Automation | Scheduling, timeouts, locking, logging, alerts and webhook-oriented workflows |
| AI integrations | Optional text classification, extraction and document question-answering integrations, disabled unless configured |
| Developer tooling | CLI, tests, examples, VS Code syntax highlighting, Dockerfile and GitHub Actions workflows |

See [LANGUAGE.md](LANGUAGE.md) for the language reference. The domain-specific guides provide more detail about [finance](FINANCE.md), [data science](DATA_SCIENCE.md), [AI engineering](AI_ENGINEERING.md) and [operations](OPERATIONS.md).

## Quick start

### Requirements

- Python 3.8 or newer.
- No third-party dependency is required for the core interpreter.
- Optional validation scripts and optional integrations may require additional packages or service credentials; consult their respective guides.

### Run from source

Clone the repository, then run an example:

```bash
git clone https://github.com/shamiursunny/plain-lang.git
cd plain-lang
python plain.py examples/hello.plain
```

Run a data-cleaning example:

```bash
python plain.py examples/clean_customers.plain
```

### Install the `plain` command

From the repository root:

```bash
python -m pip install .
plain --version
plain examples/hello.plain
```

For development installation:

```bash
python -m pip install -e .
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

A small data workflow:

```plain
load customers from "customers.csv"
set email of customers to lower(trim(email))
unique customers by email
keep customers where country = "USA"
show customers
save customers to "customers_clean.csv"
```

The exact grammar and supported expressions are documented in [LANGUAGE.md](LANGUAGE.md). See the `examples/` directory for complete programs and their sample data.

## Command-line reference

```text
plain program.plain [options]
```

| Option | Purpose |
|---|---|
| `--version` | Print the interpreter version |
| `--help` | Show command-line help |
| `--check` | Check a program without running its workflow |
| `--test` | Run in test mode; sending and alerting actions are simulated |
| `--every MINUTES` | Repeat a job at the specified interval |
| `--timeout SECONDS` | Set a maximum run time |
| `--sandbox` | Restrict file access to the job folder |
| `--offline` | Disable web access |
| `--read-only` | Disable file-saving operations |
| `--memory MB` | Set a memory limit where the operating system supports it |
| `--ai-limit N` | Limit AI calls for a run; zero disables them |
| `--ai-redact` | Mask supported personal-data patterns before sending text to a model |
| `--ping URL` | Notify a monitoring endpoint when a job finishes |
| `--env-file PATH` | Load environment variables from a local file |

Exit codes and detailed operational behaviour are described in [OPERATIONS.md](OPERATIONS.md).

## Examples and documentation

- `examples/` — runnable `.plain` programs and sample CSV data.
- [LANGUAGE.md](LANGUAGE.md) — syntax and language reference.
- [FINANCE.md](FINANCE.md) — financial and quantitative functions.
- [DATA_SCIENCE.md](DATA_SCIENCE.md) — statistics, machine learning and data workflows.
- [AI_ENGINEERING.md](AI_ENGINEERING.md) — optional AI integrations and their guardrails.
- [OPERATIONS.md](OPERATIONS.md) — deployment and unattended-job runbook.
- [ACCURACY.md](ACCURACY.md) — recorded validation methodology and results.
- [CHALLENGES.md](CHALLENGES.md) — adversarial and edge-case challenge notes.
- [COMPARISON.md](COMPARISON.md) — documented comparison with other tools.
- [SECURITY.md](SECURITY.md) — security policy and responsibility boundaries.
- [CONTRIBUTING.md](CONTRIBUTING.md) — contribution workflow.
- [CHANGELOG.md](CHANGELOG.md) — release history.

## Testing and validation

Run the main unit-test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

Additional validation scripts are included:

```bash
python tests/validate_against_scipy.py
python tests/validate_ml_stats.py
python tests/accuracy_audit.py
```

The reference-library validation scripts require their documented optional dependencies. The AI live-service check requires a configured provider and may make external requests:

```bash
python tests/live_ai_check.py
```

The repository includes GitHub Actions workflows under `.github/workflows/`. A workflow definition is not evidence that every operating-system and Python-version combination has passed; check the Actions results for the actual run status.

## Architecture

Plain is implemented in Python. The main interpreter and runtime are in [`plain.py`](plain.py). Programs are written in Plain's own `.plain` syntax and executed by that interpreter.

The repository also contains:

- A language reference and domain guides.
- Example programs and fixture datasets.
- Unit, challenge and validation suites.
- A VS Code language contribution for syntax highlighting.
- Packaging metadata in `pyproject.toml`.
- CI and release workflow definitions.

This is an interpreter-based DSL. The project does not claim to compile Plain to native machine code.

## Security and operational guidance

Before running a job against important data:

1. Review the program and its input/output paths.
2. Run `--check` to catch supported program errors.
3. Run `--test` and inspect the output.
4. Test against a copy of real data before production use.
5. Keep credentials outside source files; use environment variables or a protected environment file.
6. Review [SECURITY.md](SECURITY.md) and [OPERATIONS.md](OPERATIONS.md).

Safe-mode flags reduce specific risks but should not be treated as a complete operating-system security boundary. Only run programs and integrations you trust.

## Regulatory and responsible-use readiness

Plain documents its current security controls, AI data flows, known limitations and regulatory considerations for organisations evaluating its use in the United States, United Kingdom and European Union.

Regulatory duties depend on the product's distribution, the organisation's role, the data processed and the actual use case. Plain does not claim legal certification or guaranteed compliance with the EU AI Act, data-protection laws, product-security rules, consumer-protection laws or other legislation.

Read [REGULATORY_READINESS.md](REGULATORY_READINESS.md) for the jurisdictional overview, implementation evidence, open gaps and review schedule. The document is a technical readiness record, not legal advice.

## Known limitations

Plain is intentionally focused on small and medium-sized business data workflows. The current implementation has important boundaries:

- It is an interpreter written in Python, not a native-code compiler.
- Its machine-learning implementations are lightweight Python implementations; the project documentation describes practical dataset-size limits.
- It does not provide neural-network training, GPU acceleration or a distributed compute engine.
- Excel support is limited; see the detailed format notes in the project documentation.
- Financial calculations use ordinary floating-point arithmetic, not exact decimal accounting.
- AI functionality is optional and depends on external providers or configured local services; model output is not guaranteed to be correct.
- Performance figures and validation results are environment- and workload-specific. Consult the underlying methodology before relying on them.

See [ACCURACY.md](ACCURACY.md), [DATA_SCIENCE.md](DATA_SCIENCE.md) and [OPERATIONS.md](OPERATIONS.md) for details.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request. Bug reports should include a minimal reproducible `.plain` program, relevant input data with sensitive information removed, the Python version and the observed output.

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Author, Ownership & Proprietary Rights

**Owner and copyright holder:** Shamiur Rashid Sunny  
**Created by:** Shamiur Rashid Sunny  
**Official Website:** [https://shamiur.com](https://shamiur.com)  
**Repository:** [https://github.com/shamiursunny/plain-lang](https://github.com/shamiursunny/plain-lang)

Copyright © 2026 Shamiur Rashid Sunny. All rights reserved.  
The Plain programming language, its syntax, interpreter (`plain.py`), documentation, and associated architecture are the original creation and proprietary intellectual property of **Shamiur Rashid Sunny**, who is the owner and copyright holder. The licence remains **Proprietary, All Rights Reserved**. Unauthorized commercial redistribution, rebranding, or derivative licensing without explicit written permission from the author is prohibited. The complete licence terms are stated in [LICENSE](LICENSE) and are not changed by this documentation.

---

**Repository:** [github.com/shamiursunny/plain-lang](https://github.com/shamiursunny/plain-lang)  
**Version:** 1.10.0
