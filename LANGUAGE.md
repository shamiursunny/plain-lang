# Plain language reference (version 1.3)

Programs that run on 1.x keep running on every later 1.x. New functions may be added in 1.x. If you already made your own function with the same name, yours is used. Only the names built in at 1.0 are reserved.

## Layout

- One statement per line. Blocks are the indented lines under `if`, `else`, `repeat` and `to`. Use spaces (a tab counts as 4).
- `#` starts a comment, except inside text.
- Names use letters, digits and `_`, and cannot start with a digit. Keywords cannot be names.
- Keywords: `set to show ask add if else repeat times each in while give and or not true false`
  and the data words `load from save keep where unique sort by down of group into join with alert send`.

## Values

| Kind | Examples |
|---|---|
| number | `5`, `2.5`, `-3` (`.5` and `1e-5` also work) |
| text | `"hello"`. Write two double quotes to put one inside: `"say ""hi"""` |
| true/false | `true`, `false` |
| list | `[1, 2, 3]`, `[]` |
| row | one line of a table: `email of row` |
| table | a list of rows, made by `load` |
| nothing | what a function without `give` returns |

## Expressions, from loosest to tightest

`or` < `and` < `not` < comparisons (`=` `!=` `<` `>` `<=` `>=`) < `+ -` < `* / %` < unary `-` < `list[n]` and `x of y` < values, calls, `( )`.

- `=` compares and is case-sensitive for text. `set` is the only way to store.
- `+` adds numbers, joins text with anything (`"a" + 1` is `"a1"`), and stacks two lists or tables.
- Math needs numbers. Dividing by zero is an error.
- `if` and `while` need true or false. A number or text there is an error.
- A blank cell is never bigger or smaller than a number, so `"" > 5` is false. Math on a blank is an error: use `number(x, 0)`.
- `list[1]` is the first item. Counting starts at 1. Text can be indexed too.
- `column of table` gives the list of that column. `column of row` gives one cell.

## Statements

| Statement | Meaning |
|---|---|
| `set x to expr` | Store a value |
| `set list[n] to expr` | Replace one list item |
| `set col of table to expr [where cond]` | In every row (or the rows matching `where`), set a column. Column names act as variables inside `expr` and `cond`. New columns are created |
| `set col of row to expr` | Set one cell of one row |
| `set col of table to column(list-expr)` | Set a whole column from a list with one value per row, such as `column(rolling_avg(revenue of sales, 3))` |
| `show a, b, ...` | Print, separated by spaces. A single table prints as a grid (first 15 rows) |
| `ask x` | Read a line. Numbers become numbers |
| `add expr to list` | Append |
| `if cond` / `else if cond` / `else` | Decide |
| `repeat n times` / `repeat while cond` / `repeat each x in list-or-text` | Loops |
| `to name(a, b)` ... `give expr` | Define a function. It can be used before its definition. Defining a name twice is an error |
| `name(args)` | Call a function as a statement |
| `load t from "src" [with auth]` | Read a table from CSV, JSON or `.xlsx` (file or web address) |
| `save value to "file"` | Write `.csv`, `.json` or `.xlsx` (tables only for csv/xlsx) |
| `keep t where cond` | Keep matching rows. The others go to `removed` |
| `unique t by col[, col]` | Keep the first row per value. Blank values are never duplicates. Exact match |
| `sort t by col [down]` | Sort. Blanks go last. Numbers sort as numbers, text without regard to case |
| `group t by col[, col] into r` | One row per value (or combination) of the column(s) with `count` and the total of every number column (columns named like `id`, `zip`, `phone`, `code` are skipped) |
| `join a with b by col[, col]` | Add b's other columns to every row of a (first match, blanks if none). a keeps all its rows |
| `send value to "https://..."` | POST. Text becomes `{"text": ..., "content": ...}`; tables, lists and rows are sent as JSON |
| `alert "https://..."` | Message this address if the job fails |

## Scope

Variables made at the top are global. A function can read global names but `set` inside a function only changes the function's own copy. Lists and tables are shared, so `add` and table steps inside a function change the real one. Table steps (`keep`, `sort`, ...) inside a function change only the function's own name for it.

`removed` is a global list of rows removed by `keep` and `unique`, each with a `removed_because` column.

## Built-in functions

| Function | Result |
|---|---|
| `length(x)` | items in a list or table, letters in text |
| `number(x)` / `number(x, fallback)` | text to number. Understands `$1,200.50`, `(50)` as -50. `fallback` is used when unreadable |
| `round(x)` / `round(x, places)` | rounds halves away from zero on the number as written, like Excel (2.675 to 2 places is 2.68) |
| `random(a, b)` | whole number from a to b |
| `sum(list)`, `average(list)`, `min(...)`, `max(...)` | blanks are skipped, text is an error |
| `trim(t)`, `lower(t)`, `upper(t)`, `title(t)` | text cleanup. `trim` also collapses inner spaces. Non-text is returned unchanged |
| `replace(t, old, new)`, `contains(t, part)` | `contains` ignores case and also works on lists |
| `digits(x)` | only the digits, as text (keeps leading zeros) |
| `date(x)` | `YYYY-MM-DD`, or blank if unreadable (counted in the log) |
| `today()` | today's date |
| `split(t, sep)`, `combine(list, sep)`, `text(x)` | text and list conversion |
| `secret("NAME")` | an environment variable. Missing is an error |
| finance, statistics, dates, `pivot`, `table`, `format`, `percent`, `seed`, `normal`, ... | see `FINANCE.md` |
| data checks, `sql`, `fetch`, `post`, machine learning, metrics, `chart`, ... | see `DATA_SCIENCE.md` |
| `classify_text`, `extract_fields`, `answer_from`, `ask_model`, `embed_text`, `search_text`, `redact`, `chunk_text`, `text_similarity`, `cosine` | see `AI_ENGINEERING.md` |

## Files

- Relative paths are relative to the program's folder.
- CSV: separator is detected (`,` `;` tab `|`); UTF-8 (with or without BOM) or Latin-1. Written as UTF-8 with BOM so Excel shows accents correctly.
- Column names are made easy: lowercase, other characters become `_`, `Customer ID` becomes `customer_id`, a leading digit gets `c_`, a keyword gets a trailing `_`, repeats get `_2`, `_3`. The log shows renames.
- Cells that look like plain numbers become numbers. `007` stays text.
- JSON: a list of records, or an object holding one list. Nested records are flattened (`cust_name`); lists inside become JSON text.
- SQLite: `"shop.db#orders"` is a whole table, or `load t from "shop.db" with "select ..."`. `save t to "shop.db#orders"` replaces the table, all or nothing. JSON lines (`.jsonl`) have one record per line.
- Text: `save "text" to "report.html"` writes `.txt`, `.md`, `.html` or `.svg`.
- Excel: `"book.xlsx"` is the first sheet, `"book.xlsx#Orders"` a named sheet (any case). Dates become `YYYY-MM-DD` text. Saved files have a bold, frozen header, sensible column widths, text for numbers of 16 or more digits, and text cells are never formulas.

## Web

Addresses must start with `http://` or `https://`. Each request waits up to 20 seconds. Network errors, 5xx and 429 are retried twice (1 s, then 2 s). `with "..."` sets the `Authorization` header exactly as written, for example `"Bearer abc"`. The header is dropped if a redirect goes to another site.

## Run log, lock and exit codes

`job.log` and `job.lock` sit next to the program. Exit codes: `0` worked, `1` failed, `2` wrong options, `3` skipped (previous run still going), `130` stopped with Ctrl+C.
