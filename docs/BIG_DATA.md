# Working with big data

Plain loads a file into memory by default, which is right for files up to a few hundred thousand rows. For anything bigger, use these three tools. They use constant memory, need nothing installed (SQLite is part of Python) and keep the same language.

| Tool | Use it to |
|---|---|
| `chunks("big.csv", 100000)` | Go through a file one piece at a time with `repeat each part in ...`. Each `part` is a normal table. Works for `.csv` (comma, semicolon, tab, pipe) and `.jsonl` |
| `ingest("big.csv", "data.db#events" [, piece_size])` | Copy a file of any size into a SQLite table, a piece at a time, **all or nothing** (a failed copy leaves the old table untouched). Returns the row count |
| `export_query("data.db", "select ...", "out.csv")` | Write the answer of a query straight to a `.csv` or `.jsonl` file, however big. Returns the row count |

Reading from the database uses `load t from "data.db" with "select ..."` as before, so the heavy `group`, `join` and `sort` work is done by SQLite on disk and only the small answer comes back into memory.

## Patterns
**Running totals over a huge file**
```
set total to 0
repeat each part in chunks("events.csv", 200000)
    set total to total + sum(amount of part)
show total
```
**Summarise, then report**
```
show ingest("events.csv", "warehouse.db#events")
load g from "warehouse.db" with "select region, count(*) as orders, sum(amount) as revenue from events group by region"
show g
```
**Join a big table to a small one:** `ingest` both, then use one SQL `join` in `load ... with`.
**A safety net:** `--max-load-rows 5000000` refuses to `load` more rows than fit in memory and tells you to use `chunks` or `ingest`. `--memory 2000` stops a job that needs more than 2000 MB.

## Measured
3,000,000 rows (82 MB CSV), under a 700 MB memory limit: copied into SQLite, summarised by SQL, re-totalled with `chunks`, and a top-products file exported, in **29 seconds, with a peak of 180 MB**. The two totals matched exactly. The database was 98 MB. Numbers vary with the computer; run your own test with `--metrics-file`.

## Limits (honest)
- Speed is that of Python plus SQLite: about 100,000 rows per second for `ingest`. A database server or a compiled tool will be faster.
- `chunks` pieces are processed by Plain code, so very heavy per-row work is slower than SQL.
- The data must fit on disk, not in memory. SQLite handles hundreds of gigabytes, but one file on one computer is not a data warehouse.
- Excel and plain `.json` files are not streamed.
- Not included yet: connectors to PostgreSQL, MySQL, SQL Server, Snowflake or BigQuery, Parquet files, and parallel processing.
