# Data analysis, data engineering and machine learning in Plain

Plain 1.2 adds the everyday tools of data analysts, analytics engineers, data engineers, forward deployed engineers and data scientists.
No new words to learn: everything is a function you call, and everything works with the tables you already know.

**A note on accuracy.** No tool can promise 100% accurate predictions, and a model that scores 100% on real data has usually memorised it.
What Plain guarantees is the other kind of accuracy: the calculations are correct (checked against scikit-learn, scipy, numpy and pandas), results are repeatable,
and the tools are built to keep you honest: models are tested on data they did not train on, and every comparison includes a "just guess the most common answer" baseline.

## Which role uses what

| Role | Typical Plain work |
|---|---|
| Data analyst | `profile`, `describe`, `counts`, `histogram`, `aggregate`, `pivot`, `ttest`, `ab_test`, `chart`, HTML reports |
| Analytics engineer | `sql` models on tables, `check_unique` / `check_not_blank` / `check_in` / `check_range`, `require_columns`, `fail` |
| Data engineer | `load` and `save` for CSV, Excel, JSON, JSON lines and SQLite; `--check`, `--test`, `--every`, `--timeout`, logs, alerts |
| Forward deployed engineer | `fetch`, `post`, `json_parse`, `json_text`, `secret`, `send`, `alert`, `read_text` |
| Data scientist / ML | `split_data`, `dummies`, `fit_*`, `predict`, `probability`, metrics, `compare_models`, `cross_validate`, `kmeans` |

## Looking at data

| Function | Result |
|---|---|
| `profile(t)` | One row per column: `type` (number, text, mixed, empty), `filled`, `blanks`, `unique`, `min`, `max`, `mean`, `example`. Run it first on any new file |
| `describe(t)` | For each number column: `count blanks mean stdev min p25 median p75 max` |
| `counts(list)` | Each value with `count` and `share`, most common first |
| `histogram(list, bins)` | Equal-width bins: `bin_start bin_end count` |
| `aggregate(t, by, column, how)` | `by` is a column name or a list of names. `how` is `sum mean median min max count distinct stdev`. The result column is named like `mean_amount` |
| `first(list_or_table, n)` | The first n items or rows |
| `sql(query, "name", table, ...)` | Run SQL on tables in memory (see below) |

## Testing ideas with statistics

| Function | Result |
|---|---|
| `ttest(a, b)` | Welch two-sample test (does not assume equal spread). Row: `mean_a mean_b diff t df p` |
| `ab_test(wins_a, total_a, wins_b, total_b)` | Two-proportion z-test. Row: `rate_a rate_b lift z p` |
| `chi_square(list_a, list_b)` | Are two categories related? Row: `chi2 df p cramers_v` |
| `ci_mean(list, 0.95)` | Confidence range for an average. Row: `mean low high n` |

`p` is the two-sided p-value. A small p (for example below 0.05) means the difference would be unusual if there were no real effect. It does not say how big or important the effect is, and testing many ideas makes small p-values appear by chance.

## Charts and reports

`chart("bar" or "line" or "scatter", table, "x_column", "y_column", "Title")` returns SVG text. Save it with `save ... to "chart.svg"`.
Text can also be saved to `.html`, `.md` and `.txt`, so a report is just text you build and save:

```
save chart("bar", summary, "arm", "conversion", "Conversion") to "conversion.svg"
save "<h1>Result</h1><p>" + verdict + "</p>" to "report.html"
```

## Data engineering

**Files.** `load` and `save` handle `.csv`, `.xlsx`, `.json`, `.jsonl` (one JSON record per line) and SQLite databases (`.db`, `.sqlite`, `.sqlite3`).

```
save orders to "warehouse.db#orders"                  # replaces the table, all or nothing
load orders from "warehouse.db#orders"                # a whole table
load top from "warehouse.db" with "select region, sum(amount) as total from orders group by region"
```

Databases are opened read-only when loading. A failed save leaves the old table as it was.

**SQL on tables in memory.** `sql("select ...", "name1", table1, "name2", table2)` copies your tables into a private in-memory SQLite database,
runs the query and returns the result as a table. Joins, window functions and everything else SQLite supports work. Attaching other database files is blocked.

**Checks.** Each check returns the bad rows with a `problem` column. An empty result means the check passed.

| Function | Finds |
|---|---|
| `check_unique(t, "id")` | Repeated values (every copy is returned) |
| `check_not_blank(t, "email")` | Blank cells |
| `check_in(t, "status", ["new", "paid"])` | Values not on the list |
| `check_range(t, "amount", 0, 100000)` | Numbers outside the range, or text where a number belongs |
| `require_columns(t, ["id", "email"])` | Stops the job if columns are missing |
| `fail("message")` | Stops the job with your message, and sends your alert |

```
set bad to check_unique(orders, "order_id")
if length(bad) > 0
    save bad to "problems.csv"
    fail("Duplicate order ids found")
```

## Incremental jobs

`remembered("name", fallback)` reads a value saved by an earlier run and `remember("name", value)` saves one (numbers, text, lists, rows) in `job.state.json` next to the program.
Use them to load only new rows, as in `examples/incremental_load.plain`. In `--test` runs nothing is saved.

## Connecting to systems (forward deployed work)

| Function | Meaning |
|---|---|
| `fetch(url)` / `fetch(url, "Bearer key")` | GET. JSON answers become numbers, text, lists and rows you can open with `of`; other answers are text |
| `post(url, data)` / `post(url, data, "Bearer key")` | POST JSON and return the answer. In `--test` mode nothing is sent and it returns nothing |
| `json_parse(text)`, `json_text(value)` | Convert between text and values |
| `read_text("file")` | The text of a file (up to 50 MB) |
| `secret("NAME")` | A key or address from the environment, never written in the program |

```
set reply to fetch("https://api.example.com/orders?page=1", "Bearer " + secret("API_KEY"))
show name of customer of reply
repeat each o in orders of reply
    show id of o
```

Web calls retry network errors and 5xx answers twice, wait up to 20 seconds, never send your key to another site after a redirect, and refuse answers over 100 MB.

## Machine learning

### The workflow

```
load data from "customers.csv"
set data to dummies(data, "plan")                       # text categories become 0/1 columns
set features to ["tenure", "spend", "plan_basic"]

show compare_models(data, "churned", features, 42)      # which kind of model, honestly compared

set parts to split_data(data, 0.25, 42)                 # keep 25% aside for testing
set model to fit_logistic(train of parts, "churned", features)
set guess to predict(model, test of parts)
show "Accuracy:", percent(accuracy(churned of test of parts, guess), 1)
```

### Preparing data

| Function | Meaning |
|---|---|
| `split_data(t, test_share, seed)` | Row with `train` and `test` tables. The same seed always gives the same split |
| `dummies(t, "column")` | Replaces a text column with 0/1 columns such as `plan_basic`. Use all but one of them in linear and logistic models |
| `zscore(list)` | Puts a column on a common scale (use with `column(...)`) |

Models need numbers with no blanks. If a cell is blank or text, Plain stops and tells you the row and column.

### Models

Each `fit_*` function returns a model you keep in a variable. `predict` works the same for all of them.

| Function | Use for |
|---|---|
| `fit_linear(t, "target", features [, penalty])` | A number. Gives `intercept`, `coefficients`, `p_values` (one per feature), `r2`, `adj_r2`, `rmse`, `n`. A penalty makes it ridge regression and hides p-values |
| `fit_logistic(t, "target", features [, penalty])` | Two outcomes. The second value in sorted order (`yes` after `no`, `1` after `0`) is the positive one. Gives `intercept`, `coefficients`, `classes`. A penalty of 0.1 to 1 helps when classes split perfectly |
| `fit_tree(t, "target", features [, depth, min_rows, mode])` | A number or any categories. Defaults: depth 5, 1 row per leaf. Easy to read: `tree of model` |
| `fit_forest(t, "target", features [, trees, seed, depth, mode])` | Many trees voting. Defaults: 50 trees, depth 8. Usually more accurate than one tree |
| `fit_knn(t, "target", features [, k, mode])` | Look at the k most similar rows. Features are put on a common scale inside |
| `kmeans(t, features, groups [, seed])` | Find groups without a target. Groups are numbered from 1. Put columns on the same scale first. Tries 10 starting points and keeps the best |

`mode` is `"classify"` or `"regress"`. It is chosen for you: a target that is all numbers with more than 10 different values (or any decimals) is a number to predict, and anything else is a category.

| Function | Meaning |
|---|---|
| `predict(model, table)` | One prediction per row, to use with `column(...)`. With a single row it gives one value |
| `probability(model, table)` | Chance of the positive outcome, for two-outcome models |

### Measuring

| Function | Meaning |
|---|---|
| `accuracy(actual, guess)` | Share correct |
| `precision(actual, guess, positive)`, `recall(...)`, `f1(...)` | For the outcome you care about. Precision: of the ones flagged, how many were right. Recall: of the real ones, how many were found |
| `confusion(actual, guess)` | Table of `actual predicted count` |
| `auc(actual, scores, positive)` | How well scores rank positives above negatives (0.5 is chance, 1 is perfect) |
| `mae`, `rmse`, `r2_score(actual, guess)` | For number predictions |
| `compare_models(t, "target", features, seed)` | Trains the sensible models on 75% and scores them on 25%. **Always includes a baseline.** A model that does not beat the baseline has learned nothing. A model that fails is listed with a note instead of hiding the others |
| `cross_validate(t, "target", features, "tree", folds, seed)` | Repeats the test on several splits. Gives `score` (average) and `spread`. Kinds: `linear logistic tree forest knn` |

### Reading results honestly

- Accuracy alone misleads when one outcome is rare. Check the baseline, precision, recall and `confusion`.
- A big gap between training accuracy and test accuracy means overfitting.
- Always judge on the test part, never the training part.
- Coefficients show association in this data, not cause.
- Keep the seed fixed so you and your reviewer see the same numbers.

### Speed and size

Models are written in plain Python, so they are for small and medium data. Measured on a laptop-class machine:

| Data | Linear | Logistic | Tree | Forest (50 trees) | K-means (4 groups) |
|---|---|---|---|---|---|
| 1,000 rows, 8 columns | instant | 0.1 s | 0.1 s | 0.8 s | 1.5 s |
| 5,000 rows, 10 columns | instant | 0.4 s | 0.4 s | 7 s | 8 s |

Up to about 20,000 rows is comfortable. For millions of rows, deep learning, GPUs or text and image models use specialised tools.

## Checked against reference libraries

`tests/validate_ml_stats.py` (needs `numpy scipy pandas scikit-learn`) compares 82 results:

- Hypothesis tests, confidence intervals, chi-square, `describe`, `histogram`, `aggregate`, `dummies` against scipy and pandas.
- Linear and ridge regression coefficients, R-squared, adjusted R-squared and p-values against scikit-learn and the textbook formulas.
- Logistic regression coefficients and probabilities (with and without a penalty) against scikit-learn.
- Regression trees give the same predictions as scikit-learn. Classification trees have the same first split, size and training accuracy. Where several splits are equally good scikit-learn picks randomly (it disagrees with itself between seeds), so test predictions can differ by a few rows.
- Nearest neighbours predictions identical to scikit-learn. Forest accuracy within 5 points of scikit-learn's.
- K-means: the same clusters and total spread as scikit-learn on clearly separated groups.
- Accuracy, precision, recall, F1, AUC (including ties), confusion matrix, MAE, RMSE, R-squared against scikit-learn.
- SQL results against pandas.

## Not included

Neural networks and deep learning, gradient boosting, text and image models, model files that other languages can load, feature selection and tuning searches,
time series models such as ARIMA, and distributed or very large data. Saving a model works with `save model to "model.json"`, and
`json_parse(read_text("model.json"))` loads it back, but only Plain can use that model.
