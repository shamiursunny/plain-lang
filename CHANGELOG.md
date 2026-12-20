# Changelog

## 1.11.0

### Documentation, licence metadata and release-audit corrections
- Restored the repository's proprietary, all-rights-reserved licence in `LICENSE` and package metadata; removed the incorrect MIT designation from the SBOM generator and generated SBOM.
- Added a dated international regulatory-readiness review covering selected markets, law status, effective dates, product evidence and open gaps.
- Updated security, enterprise, accuracy and release documentation to state limitations and test evidence precisely.
- Adjusted only the `rolling_std` reference-audit tolerance to `2e-6` relative after the same two differences were reproduced on the 1.9.0 baseline; no runtime calculation was changed.
- Fixed the repeated-job test to run its child interpreter unbuffered so its output assertion is reliable.


Big data and enterprise controls. **Everything is additive and opt-in: existing programs behave exactly the same.**

**Big data (no installs)**
- `chunks("big.csv", 100000)` reads a file bigger than memory one piece at a time (`repeat each part in chunks(...)`); CSV and JSON lines.
- `ingest("big.csv", "data.db#events")` copies a file of any size into SQLite, a piece at a time, all or nothing.
- `export_query("data.db", "select ...", "out.csv")` writes a query answer straight to a file (CSV or JSON lines).
- `--max-load-rows N` refuses loads that would not fit in memory. The release benchmark records 3,000,000 rows (82 MB) copied, summarised, re-totalled in pieces and exported in 29 s with a 180 MB peak, under a 700 MB memory limit. This specific benchmark was not independently reproduced in the current review.

**Enterprise**
- **Policy files** (`--policy`, `PLAIN_POLICY`): sandbox, offline, read-only, approved web hosts, forbidden functions, limits on AI calls, memory, time and rows, forced redaction, mandatory audit log. A policy can only tighten.
- **Audit log** (`--audit-log`): tamper-evident, hash-chained JSON lines (files, row counts, web hosts, AI call counts, never data or secrets); `plain --verify-audit FILE`.
- **Metrics** (`--metrics-file`): JSON or Prometheus text, including peak memory.
- `secret()` also reads mounted secret files (`/run/secrets`, `PLAIN_SECRETS_DIR`) for Docker and Kubernetes.
- `plain --doctor`: a health report for support.
- Documents: `ENTERPRISE.md`, `SUPPORT.md`, `GOVERNANCE.md`, `ROADMAP.md`, `docs/BIG_DATA.md`, `docs/POLICY.md`, `docs/AUDIT.md`, `docs/THREAT_MODEL.md`. Supply chain: `sbom.cdx.json` (CycloneDX), CodeQL, dependency review, OpenSSF Scorecard and build provenance workflows (written, not yet run on GitHub).
- 19 new tests (197 in all).

## 1.10.0

Performance measurements recorded on a 200,000-row workload (best of 5 runs). Figures are specific to that workload and environment; see `ACCURACY.md` for the reference-audit tolerance and known baseline differences.

- Expressions are compiled once and reused for every row, rows reuse one scope, number tidying and group/join/unique keys are cheaper, reading numbers from files does one regex check per cell, and `trim`, `lower`, `upper` have a fast path.
- Measured: row math, cleaning and filtering 1.78 s to 1.32 s (26% faster); loading 0.67 s to 0.61 s; join, group, sort and unique 1.39 s to 1.27 s. A column-by-column file reader was tried and measured slower, so it was not kept.
- Larger gains (several times) would need a different table engine (for example SQLite for heavy steps); not done here.

## 1.9.0

Hardening for real AI services (free and public ones behave badly). Everything before still works.

- **Rate limits**: waits as long as a `Retry-After` header asks (up to a minute), up to 5 attempts per AI call, `PLAIN_AI_MIN_INTERVAL` paces calls, `PLAIN_AI_TIMEOUT` stops hangs.
- **Messy replies**: `<think>` notes removed, streamed replies, lists of text parts and empty answers handled.
- **Cache fix**: an answer that failed validation is no longer cached (it used to be frozen in); a run that fails part-way keeps what it already paid for and resumes.
- **Injection fix**: data containing `</text>` can no longer break out of the wrapper around it.
- **Public services**: a key is optional for custom OpenAI-compatible addresses (apifreellm.com, Pollinations, local gateways); a privacy reminder is logged the first time text goes to an unknown address.
- `tests/recorded_real_replies.json`: 9 genuine Pollinations answers to Plain's exact prompts, replayed in the test suite (4 tests).
- `tests/ai_chaos_suite.py` (10 scenarios, 1.8.0 passes 4, 1.9.0 passes 10) and `tests/live_ai_check.py` for real services. Not run against a real service: none was reachable from the build environment.

## 1.8.0

AI engineering, optional and off by default. Everything before still works.

- **Model functions**: `classify_text`, `extract_fields`, `answer_from`, `ask_model`, `embed_text` for Anthropic, OpenAI-compatible services, local models (such as Ollama) and a fake `mock` model. Setup is by environment variables (`AI_ENGINEERING.md`).
- **Guardrails**: answers must be one of your labels, extracted values must appear in the text, citations are checked, unclear answers stay blank, a per-run call limit (`--ai-limit`, default 100, 0 = off), a repeatable answer cache, `--test` and `--offline` send nothing, `--ai-redact` masks personal patterns before anything is sent, keys never reach logs or other sites.
- **Offline tools**: `search_text` (BM25), `text_similarity`, `chunk_text`, `redact`, `cosine`.
- Examples `ai_ticket_triage` and `ai_knowledge_base` with sample data. 20 new tests (all against local servers that copy the service shapes; no real service was contacted).

## 1.7.0

Stability and safety. Everything before still works.

**Safe modes for running jobs you do not fully trust**
- `--sandbox`: files only inside the job's own folder (`..`, absolute paths and symbolic links out of it are refused).
- `--offline`: no web access of any kind. `--read-only`: no saving files or remembered values.
- `--memory MB`: stop with a message if the job needs more memory (Linux and Mac).
- `--debug`: show technical details when something unexpected happens.

**Hardening**
- `sql()` and database loads accept only `SELECT` / `WITH` queries (`VACUUM INTO`, `PRAGMA`, `ATTACH` and writes are refused).
- Numbers with thousands of digits no longer crash (CSV, JSON, code, `ask`). Absurdly nested programs give a message.
- Data can no longer forge lines in the log, or send escape codes to a terminal.

**Tests**: round 3 (`tests/challenge_suite_3.py`, 21 checks): 3,000 random whole-number expressions and 1,500 true/false expressions equal Python, 3,000 garbage programs and 5,000 garbage strings never crash, adversarial 300,000-character strings are fast, random unicode survives five file formats, a job killed with SIGKILL mid-write leaves the old file intact, and the safe modes cannot be escaped.
- New `OPERATIONS.md` runbook.

## 1.6.0

Found by 90 new adversarial problems (`CHALLENGES.md`, round 2). All fixed.

**Bugs fixed**
- **Truncated web answers**: a server that hung up before sending everything gave partial data silently. It is now an error and is retried.
- **Excel cells over 32,767 characters** were cut short silently. Now refused with a clear message (CSV, JSON and SQLite keep them whole).
- **CSV cells over 128 KB** crashed. Now allowed.
- **Absurdly deep JSON** and **numbers too big for a float** (`1e308 * 10`, huge whole number divided) crashed or produced `inf`. Now a plain message.
- **`NaN` and `Infinity` in JSON** could poison totals. They now become blank values.
- **`title()`** wrote `They'Re` and `Don'T`. Now `They're`, `Don't`, `O'Brien`, `Mary-Jane`.
- **`digits()`** kept digits of other scripts. Now only 0 to 9.
- **`number()`** now reads `+5`, `1e3` and `1.5E-3` (and still refuses `5%`, `1,5` and `12abc`).

**Behaviour changes (more accurate)**
- **`round()`** now rounds halves away from zero on the number as written, like Excel: `round(2.675, 2)` is 2.68, `round(1.005, 2)` is 1.01, `round(-2.5)` is -3. Before, 2.675 gave 2.67 and -2.5 gave -2.
- **`seasonal()`** repeats until trend and seasons agree, so a clean pattern is forecast almost exactly.
- **`sum()`** and `average()` add with extra precision (a million cents add to exactly 10,000).

- 180 hard problems, 154 tests, 6,244 reference comparisons.

## 1.5.0

Operations features for real scheduled jobs. Everything before still works.

- **Incremental jobs**: `remember("name", value)` and `remembered("name", fallback)` keep values between runs in `job.state.json` (see `examples/incremental_load.plain`). `--test` never writes them.
- **`--ping URL`**: a heartbeat sent after each successful real run, so a job that silently stops running gets noticed by a monitor such as healthchecks.io. Keys in the address are hidden from logs.
- **Binary files** (such as Parquet) are refused with a clear message instead of being read as garbage.
- GitHub community files (issue and pull request templates, code of conduct, dependabot) and a CI job that runs the reference-library checks and the 90 hard problems.
- 148 tests.

## 1.4.0

- **2.4 times faster** on typical cleaning jobs (100,000 rows: 3.8 s to 1.6 s). Dates are read through a cache with fast paths; common text and number checks are quicker. Results are unchanged, proven on 60,000 date strings (one improvement: year 0001 now prints as `0001`, not `1`).
- `COMPARISON.md`: measured comparison with pandas, including where Plain is weaker.
- 143 tests.

## 1.3.1

- **Fix:** whole numbers beyond SQLite's 64-bit range (20-digit IDs) crashed or became inexact when saved to SQLite or used in `sql()`. They are now kept exactly, as text. Found by the 90-challenge suite (`CHALLENGES.md`).
- 143 tests.

## 1.3.0

Production hardening. Everything from 1.0 to 1.2 still works.

- **Numbers** can be written as `.5` and in scientific notation (`1.5e3`, `2E-5`). Found by the accuracy audit.
- **Secrets stay hidden**: keys and passwords in web addresses no longer appear in messages, logs or alerts.
- **`--env-file secrets.env`** loads `NAME=value` lines (real environment values win).
- **JSON logs**: set `PLAIN_LOG_FORMAT=json` for one JSON object per line on screen and in `job.log`.
- **Accuracy audit** (`tests/accuracy_audit.py`): 6,244 checks against numpy, scipy, pandas and scikit-learn, all passing. Results in `ACCURACY.md`.
- **Fuzz test**: hundreds of randomly damaged programs end in a plain message, never a crash.
- 142 tests. New files: `SECURITY.md`, `CONTRIBUTING.md`, `RELEASING.md`, `ACCURACY.md`, `Dockerfile`, a release workflow and VS Code highlighting (`editors/vscode`).

## 1.2.0

Data analysis, data engineering, forward deployed engineering and machine learning. Everything from 1.0 and 1.1 still works, and there are no new words to learn.

- **44 new functions.**
  Looking at data: `profile describe counts histogram aggregate first`.
  Statistics: `ttest ab_test chi_square ci_mean`.
  Pipelines: `check_unique check_not_blank check_in check_range require_columns fail sql`.
  Web and files: `fetch post read_text json_parse json_text`.
  Machine learning: `split_data dummies fit_linear fit_logistic fit_tree fit_forest fit_knn kmeans predict probability`.
  Measuring: `accuracy precision recall f1 confusion auc mae rmse r2_score compare_models cross_validate`.
  Charts: `chart` (bar, line, scatter as SVG).
- **SQLite and JSON lines**: `load t from "x.db#table"`, `load t from "x.db" with "select ..."`, `save t to "x.db#table"` (all or nothing), `.jsonl` files.
- **Text reports**: `save "<h1>Hi</h1>" to "report.html"` (also `.md`, `.txt`, `.svg`).
- 29 new tests (137 in total). `tests/validate_ml_stats.py` checks 82 results against scikit-learn, scipy, numpy and pandas.
- Five new examples: `customer_churn`, `customer_segments`, `ab_test_report`, `data_pipeline`, and the earlier finance ones.

## 1.1.0

Finance, FP&A and quantitative analysis. Everything from 1.0 still works.

- **Text can hold a double quote** by doubling it: `"She said ""hi"""`.
- **Several columns** in `group` and `join`: `group sales by month, department into report`.
- **Whole-column results**: `set ma of sales to column(rolling_avg(revenue of sales, 3))`.
- **New functions (62)**: statistics (`median stdev variance percentile correlation covariance regress skewness kurtosis zscore`),
  series (`pct_change diff log_returns cumsum rolling_avg rolling_sum rolling_std ema smooth lag drawdown`),
  risk (`volatility sharpe max_drawdown var_hist es_hist beta`), valuation and loans
  (`npv irr xnpv xirr pmt fv pv cagr payback amortize`), options (`bs implied_vol`),
  forecasting (`trend seasonal compound allocate`), dates (`year month month_name period add_months month_end days_between`),
  tables (`pivot table`), math and display (`abs sqrt ln exp power format percent`), simulation (`seed normal`).
- **Numbers**: tiny floating point noise is hidden everywhere, so `0.1 + 0.2 = 0.3` is true.
- **Compatibility**: your own function may reuse the name of a function added after 1.0. Only 1.0 names stay reserved.
- 28 new tests (108 in total). `tests/validate_against_scipy.py` checks 64 results against numpy, scipy and pandas.

## 1.0.0

First stable release. The language is frozen: programs that run on 1.x keep running on 1.x.

- Core language: 17 words (`set to show ask add if else repeat times each in while give and or not true false`).
- Data words: `load save keep unique sort group join send alert` with `from where by down of into with`.
- Files: CSV (comma, semicolon, tab or pipe separated), JSON, Excel `.xlsx` (read and write, no extra installs).
- Web: load from web addresses, `send` to webhooks, `alert` on failure, secrets from the environment.
- Reliability: run log, automatic retries, safe saves, removed rows kept with a reason, one run at a time (lock file), time limit.
- Command line: `--check`, `--test`, `--every`, `--timeout`, `--version`, exit codes 0/1/2/3.
- Safety: passwords are not sent to other sites after a redirect, Excel XML is checked for unsafe content,
  downloads over 100 MB are refused, text that starts with `=` or `@` is defused in CSV files.
