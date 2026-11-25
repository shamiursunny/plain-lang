# Changelog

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
