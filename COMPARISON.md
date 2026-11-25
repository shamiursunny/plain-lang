# How strong is Plain compared with other tools?

"Stronger" depends on the job. Plain is **not** more powerful than Python, R, SQL or a database: it is built on Python and cannot do anything they cannot.
Where it aims to be stronger is **safety and simplicity for everyday business data jobs**. Both sides are measured below.

## Speed (measured)

Same job in both: read 100,000 orders, clean emails and dates, flag big orders, remove duplicates, total by region, save two files.

| Tool | Time | Lines |
|---|---|---|
| Python + pandas | 0.59 s | 8 |
| **Plain 1.4** | **1.57 s** | 8 |
| Plain 1.3.1 (before the speed work) | 3.83 s | 8 |

pandas is about 2.7 times faster. Plain 1.4 is 2.4 times faster than 1.3.1 (date reading was the main cost). Databases and compiled tools are faster again, and Plain is not meant for millions of rows.

## Silent mistakes (measured on a 3-row file with common traps)

| Trap | pandas (default habits) | Plain |
|---|---|---|
| Zip codes `01234`, `00501` | Silently become `1234` and `501` | Kept as `01234` and `00501` |
| A date that is not a date | `NaN`, no message (with the usual `errors="coerce"`) | Blank, and the log counts it ("1 value(s) could not be read") |
| Duplicate rows | Dropped, nothing recorded | Dropped, and kept in `removed` with the reason; the log says how many |
| Text in a number column (`$1,200.50`, `N/A`) | `sum()` returned the text `$1,200.50` (it joined strings) | Stops: `sum needs numbers, but found "$1,200.50"` and shows the fix |

Careful pandas users avoid every one of these with extra code (`dtype=str`, `errors="raise"`, logging). The difference is that Plain does the safe thing by default.

## Where Plain is stronger

- **Safe defaults** for data work (above), and errors that say the line and the fix.
- **Nothing to install**: one file, Python's standard library only, so no version clashes or supply-chain risk from packages.
- **Job features built in**: retries, failure alerts, run log, one run at a time, time limit, `--test` mode, secrets kept out of logs.
- **Reads like English**: 33 words, no types, no imports. Finance, statistics, SQL, charts and simple machine learning work without choosing and installing libraries.
- **Checked**: 143 tests, 6,244 comparisons with numpy, scipy, pandas and scikit-learn, and 90 hard problems with known answers.

## Where other tools are stronger

- **Speed and scale**: pandas, DuckDB, Spark and databases handle far more data, far faster.
- **Ecosystem**: Python and R have thousands of libraries; Plain has what is in this folder.
- **General programming**: Plain has no classes, files-as-modules, concurrency or user interfaces.
- **Machine learning breadth**: no neural networks, boosting or GPU work.
- **Exact decimal money**: Plain uses ordinary floating point numbers.

## The honest summary

Plain is the stronger choice when the job is a repeatable business data task and getting it **safely right** matters more than raw speed. For anything else, use the specialised tool.
