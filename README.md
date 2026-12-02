# Plain

The easiest language for cleaning business data, building reports and automating routine jobs.
One file, no dependencies, Python 3.8 or newer.

```
load customers from "customers.csv"
set email of customers to lower(trim(email))
unique customers by email
keep customers where country = "USA"
save customers to "customers_clean.xlsx"
```

## FP&A and quantitative analysis

Variance analysis, rolling forecasts, valuation, loans, risk measures, options and simple simulations are built in. See `FINANCE.md`
and the examples `budget_vs_actual`, `dcf_and_loan`, `forecast`, `risk_report` and `options`.

```
load actuals from "actuals.csv"
set variance of actuals to amount - budget
set growth of actuals to column(pct_change(amount of actuals))
show "IRR:", percent(irr([-250000, 60000, 85000, 95000, 110000]), 1)
```

## Data analysis, data engineering and machine learning

Profile and test data, build pipelines with SQL and checks, call web APIs, and train and honestly compare models (regression, logistic, trees, forests, nearest neighbours, k-means). See `DATA_SCIENCE.md` and the examples `customer_churn`, `customer_segments`, `ab_test_report` and `data_pipeline`.

```
load data from "customers.csv"
show compare_models(data, "churned", ["tenure", "spend"], 42)   # always includes a baseline
set parts to split_data(data, 0.25, 42)
set model to fit_forest(train of parts, "churned", ["tenure", "spend"])
show "Accuracy:", percent(accuracy(churned of test of parts, predict(model, test of parts)), 1)
```

No tool can promise 100% accurate predictions. Plain guarantees correct calculations (checked against scikit-learn, scipy and pandas) and keeps results honest with held-out test data and baselines.

## Production checklist

Read `OPERATIONS.md` (runbook), `SECURITY.md` (what is protected and what is your job), `ACCURACY.md` (what was measured) and `RELEASING.md`. In short:
`--check`, then `--test`, then a real run on a copy of the data; secrets in the environment or `--env-file`; `alert` near the top; `--ping` to a monitor; `--timeout`; `remembered`/`remember` for load-only-new-rows jobs; a scheduler;
and `PLAIN_LOG_FORMAT=json` if your log tool wants JSON. A `Dockerfile` and a GitHub release workflow are included (not run by the author).

Hard-problem results: `CHALLENGES.md` (180 of 180 pass, in two rounds).

How Plain compares with other tools, measured honestly: `COMPARISON.md`.

## AI engineering (optional, off by default)

Classify and extract from text, search your documents and answer from them, with guardrails: answers must be one of your labels, extracted values must really appear in the text, citations are checked, unclear cases are left blank for a person, calls are limited and cached, and `--test` / `--offline` send nothing. Works with Anthropic, OpenAI-compatible services and local models. See `AI_ENGINEERING.md`. The core of Plain stays deterministic and uses no AI unless you set it up. Works with free OpenAI-compatible services such as apifreellm.com and Pollinations (see `AI_ENGINEERING.md`; use made-up data on public services). Tested against a hostile fake service; run `tests/live_ai_check.py` to test your real one.

## Install

Either use it as a single file:

```
python plain.py myjob.plain
```

or install the `plain` command:

```
pip install .
plain myjob.plain
```

## Try it

```
cd examples
python ../plain.py clean_customers.plain
```

## The command line

| Command | What it does |
|---|---|
| `plain job.plain` | Run the job |
| `plain job.plain --check` | Look for mistakes, run nothing |
| `plain job.plain --test` | Run it but send nothing (`send` and `alert` only print) |
| `plain job.plain --every 30` | Run again every 30 minutes, and keep going after a failure |
| `plain job.plain --timeout 600` | Stop the job if it runs longer than 600 seconds |
| `plain job.plain --sandbox` / `--offline` / `--read-only` | Safe modes: files only in the job's folder / no web / no saving |
| `plain job.plain --memory 2000` | Stop if the job needs more than 2000 MB (Linux and Mac) |
| `plain job.plain --ai-limit 100` / `--ai-redact` | Most AI calls per run (0 = AI off) / mask personal patterns before any text goes to a model |
| `plain job.plain --ping https://...` | Tell a monitor each time the job finishes (detects a job that never runs) |
| `plain job.plain --env-file secrets.env` | Load `NAME=value` secrets from a file (keep it out of Git) |
| `plain --version` | Show the version |

Exit codes: `0` worked, `1` the job failed, `2` wrong options, `3` skipped because the previous run is still going.

## Running jobs unattended

1. Run `plain job.plain --check`, then `plain job.plain --test`, then a real run.
2. Put web addresses and keys in environment variables and read them with `secret("NAME")`. Never write them in the program.
3. Add `alert secret("ALERT_URL")` near the top. If the job fails you get a message with the line and the reason.
4. Schedule it.
   - Mac/Linux, every day at 7:00: `0 7 * * * cd /path/to/job && plain job.plain --timeout 900`
   - Windows: Task Scheduler, action `plain job.plain --timeout 900`, start in the job's folder.
   - Or let Plain repeat itself: `plain job.plain --every 60`.
5. Read `job.log` (next to the program) when something looks off. It rotates at 1 MB.

Only one copy of a job runs at a time. A second copy exits with code 3. A lock left behind by a crash is ignored after 6 hours (or after twice the `--timeout` plus a minute).

## What is built in for reliability

- A run log of every step, with row counts.
- Rows removed by `keep` or `unique` are never lost: they are kept in `removed`, each with a reason.
- Files are written completely before they replace the old one.
- Web calls retry network errors and server errors (5xx, 429) twice. Wrong addresses and passwords (4xx) fail at once.
- Errors say the line, show the line, and say how to fix it. Errors inside table steps name the row.
- Passwords are not sent to another site after a redirect. Downloads over 100 MB are refused.
- Excel files are checked for unsafe XML. Text starting with `=` or `@` is defused when saved to CSV.

## Tests

```
python -m unittest discover -s tests -v
```

178 tests cover the language, data steps, CSV/JSON/Excel/SQLite, finance, statistics and machine learning functions, web calls against a local test server, and the command line.
`python tests/validate_against_scipy.py` and `python tests/validate_ml_stats.py` (they need numpy, scipy, pandas and scikit-learn) compare 146 results with those libraries, and `python tests/accuracy_audit.py` runs 6,244 checks on random and real data.
`.github/workflows/tests.yml` runs them on Linux, Windows and macOS with Python 3.8, 3.10 and 3.12.

## Honest limits

- Models run in plain Python: comfortable up to about 20,000 rows (a 50-tree forest on 5,000 rows takes about 7 seconds). No neural networks, boosting, or GPU work.
- Plain is an interpreter written in Python. It handled 100,000 rows of cleaning, de-duplicating, grouping and saving in about 2.5 seconds on a test machine. Files with many millions of rows need a database or a tool built for that.
- Excel: first sheet or `file.xlsx#SheetName`; one sheet per `save`; formulas are read as their last saved result; no `.xls`, no charts or formatting beyond a bold, frozen header row.
- Finance functions use ordinary floating point numbers, not exact decimals. Round results to cents with `round(x, 2)`. Plain is an analysis tool, not an accounting ledger, and nothing it prints is financial advice.
- No sending email directly. Send to a webhook (Slack, Discord, Make, Zapier, n8n) or an automation tool that emails.
- Ambiguous dates such as `03/04/2024` are read month first unless that is impossible.
- Tested on Linux with Python 3.12 by the author. The Windows and macOS runs are set up in `tests.yml` but must be run by you.

The full language is described in `LANGUAGE.md`.
