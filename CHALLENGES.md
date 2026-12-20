# The 90 challenges

`python tests/challenge_suite.py` runs the first 90 hard problems (9 domains x 10) whose correct answers are known **independently of Plain**: textbook values, exact fractions, brute-force recomputation, conservation rules (totals must add up, nothing may be lost) and published reference results.

**Result: 90 of 90 pass.**

**What this does and does not show.** It shows Plain gets these hard cases right. It does not show that Plain can do anything other tools cannot: Python, R, Excel and SQL can solve every one of these too, and no test can prove 100% accuracy on every possible input. The current recorded evidence is 201 passing challenge checks across three suites (90 + 90 + 21), 197 unit tests, and 6,244 reference comparisons under the documented `rolling_std` tolerance. These are finite test results, not a guarantee of correctness for every possible input.

**What the suite found while being written:** a tolerance that was too strict for Anscombe's third dataset (Plain matched numpy to every digit), and one real bug, fixed in 1.3.1: integers larger than SQLite's 64-bit limit crashed or turned into inexact decimals. They are now stored as text and stay exact.


## Data cleaning

1. dates in 9 formats, leap day valid, 2023-02-29 refused
2. money text: $1,200.50  (50.00)  euro 2,000  1,234; refuses 1,5
3. leading zeros (zip codes, IDs) never destroyed
4. 600 rows with 200 hidden duplicates (case, spaces): exactly 400 survive, 200 kept as proof
5. phone numbers in 5 styles reduce to the same digits
6. messy headers: spaces, keywords, repeats, leading digit
7. unicode, emoji, quotes, commas, line breaks survive CSV/Excel/JSON/SQLite
8. comma, semicolon, tab and pipe files give the identical table
9. blank cells: skipped by sum, never bigger or smaller than a number
10. text starting with = or @ cannot become a spreadsheet formula

## Finance and FP&A

1. NPV equals exact fraction arithmetic
2. IRR: known answers, and NPV at that rate is zero (200 random projects)
3. XIRR and XNPV reproduce the worked example in Microsoft's documentation
4. 30-year $200,000 mortgage at 5%: payment 1,073.64, lifetime interest 186,511.57
5. 100 random loans: schedule ends at zero and repays exactly the principal
6. allocate: 300 random splits in cents always add up to the cent
7. budget vs actual with missing lines: every variance matches brute force
8. CAGR 100 to 200 over 5 years is 14.8698%
9. payback period 2.5 years; never-paid-back is blank
10. pivot and group totals both equal the grand total (20,000 rows)

## Quant and risk

1. Black-Scholes textbook values (call 10.4506, put 5.5735, delta 0.6368)
2. put-call parity on 500 random options
3. implied volatility recovers the volatility that made the price (200 random)
4. every Greek matches a finite-difference check
5. VaR and expected shortfall on returns with known percentiles
6. max drawdown of 100,120,90,130,65 is exactly -50%
7. Sharpe ratio of 1% and 3% returns is square root of 2
8. beta of an asset moving exactly twice the market is 2
9. yearly volatility is daily volatility times the square root of 252
10. 20,000 simulated draws: right average and spread, and repeatable with a seed

## Statistics

1. Anscombe's quartet: four different shapes, identical fit (slope 0.500, intercept 3.00, r 0.816)
2. Welch t-test matches the exact answer (t 3.7066, p 0.003698)
3. chi-square 2x2 (16.667, p 4.4557e-05)
4. 95% confidence interval for [2,4,4,4,5,5,7,9] is 3.2125 to 6.7875
5. 95th percentile of 1..100 is 95.05 (linear interpolation)
6. symmetric data: skew exactly 0, excess kurtosis -1.2
7. perfect line has correlation 1; a perfect parabola has correlation 0
8. Simpson's paradox (kidney stones): A wins both groups, B wins overall
9. A/B test 120/1000 vs 150/1000: z 1.9630, p 0.04964
10. variance of 1,000,000,004 / 007 / 013 / 016 is exactly 30 (naive formulas fail here)

## Forecasting and time

1. a straight-line series is forecast exactly
2. seasonal forecast of a noiseless trend-times-season series is within 3%
3. compound growth: 100 at 10% for 5 periods is 161.051
4. exponential moving average of 1,2,3 (span 3) is 1, 1.5, 2.25
5. rolling average and sum over a window of 3
6. percent changes rebuild the original prices
7. drawdown of 100,120,90,130 is 0, 0, -25%, 0
8. year over year on 5% annual growth is 5% for every month
9. month ends and leap years: 2000 and 2024 leap, 2023 and 2100 not; Jan 31 + 1 month
10. quarter boundaries and a leap-year day count

## Data engineering

1. left join keeps every row and reports the exact number with no match
2. group totals add up to the overall total (20,000 rows)
3. 5,000 rows round-trip through SQLite exactly
4. a failed save never damages the existing file or table
5. running a pipeline twice gives byte-identical outputs
6. Excel: 100,000 rows written and read back exactly
7. unique and keep: nothing is lost (kept + removed = original, as sets)
8. 20-digit IDs stay exact in CSV, Excel, JSON and SQLite
9. a runaway job is stopped by --timeout; a second copy is skipped
10. SQL over tables gives the same answers as brute force

## Machine learning

1. XOR: a tree learns it perfectly, a straight-line model cannot
2. linear regression recovers 5 known coefficients exactly from noiseless data
3. k-means separates 5 well-separated groups perfectly
4. nearest neighbours on iris and wine identical to scikit-learn
5. pure noise: a forest memorises training data but scores about 50% on new data
6. compare_models always shows a baseline, and on noise nothing beats it by much
7. same seed gives the identical model, repeatedly
8. AUC is 1 for perfect ranking and about 0.5 for random scores
9. undefined metrics are blank, not crashes or fake numbers
10. a saved model loads back and predicts identically

## APIs and reliability

1. two server failures are retried and then succeed (exactly 3 requests)
2. a wrong address (404) fails at once with no retries
3. a password goes to the site you named, never to another site after a redirect
4. POST body arrives as exactly the JSON that was sent
5. deeply nested JSON is navigated correctly
6. paging through an API collects all 47 items, none twice
7. keys in web addresses never appear in errors or logs
8. a failing job sends an alert naming the line and the reason
9. --test mode sends nothing at all
10. garbage from a server gives a plain message, never a crash

## Language core

1. order of operations: 2 + 3 * 4 - 6 / 2 = 11
2. 0.1 + 0.2 = 0.3 and 1.1 * 3 = 3.3 are true
3. whole numbers never lose a digit (20-digit arithmetic)
4. scientific notation and leading-dot numbers
5. factorial 20 and Fibonacci 30 by recursion are exact
6. infinite recursion ends with a message, not a crash
7. list positions count from 1, and mistakes say so
8. a number or text is refused where true/false is needed
9. quotes inside text, empty text and text joins
10. division by zero, unknown names and wrong argument counts all give plain messages

# Round 2: 90 harder, adversarial problems

`python tests/challenge_suite_2.py`. **90 of 90 pass** (after the fixes listed in the changelog for 1.6.0). Round 2 was written to break things: awkward files, boundary cases, hostile servers and numeric extremes.


## Data cleaning

1. Windows line endings, BOM and trailing blank lines
2. RFC 4180: quoted newlines, commas and doubled quotes
3. rows with too few or too many cells never crash or shift columns
4. header-only and empty files give empty tables that save and reload
5. blank and repeated headers get distinct usable names
6. number(): +5, 1e3, 1.5E-3 read; 5% and 1,5 refused, never guessed
7. two-digit years and day/month order that is only possible one way
8. trim collapses tabs, newlines and non-breaking spaces
9. title() handles they're, O'Brien, don't, hyphens
10. digits() keeps only 0-9, not other scripts' digits

## Finance and FP&A

1. IRR with two valid answers returns the lower one, and it is a true root
2. IRR with no solution says so
3. NPV at 0% is the sum, at -50% works, at -100% is refused
4. XNPV with dates out of order equals the formula
5. 0% loan: equal payments, zero interest; fractional periods refused
6. allocate: refunds, 50 billion, one weight; bad weights refused
7. rounding like Excel: 2.675 -> 2.68, 1.005 -> 1.01, -2.5 -> -3, 0.5 -> 1
8. CAGR of a decline: 200 to 100 in 5 years is -12.94%
9. a million cent amounts add to exactly 10,000
10. pmt at 0% and at an extreme rate

## Quant and risk

1. options at extremes: tiny time, tiny volatility, deep in/out of the money
2. implied vol refuses a price below intrinsic value
3. put-call parity for 10 years at 20% interest
4. 99.9% VaR on 1,000 returns equals the exact percentile
5. drawdown: rising prices 0, falling to zero -100%
6. Sharpe: negative for losing strategy; constant returns refused
7. constant series give a message, not NaN (correlation, beta)
8. log returns of zero or negative prices are blank, not errors or NaN
9. normal(): zero spread is exact; same seed same draws, different seed different
10. Greeks keep their signs and bounds across 300 random options

## Statistics

1. Welch t-test with a tiny p-value (about 1e-40) keeps 6 digits
2. percentile edges: 0, 100, one value, two values
3. chi-square on a 3x4 table matches scipy
4. 99.9% confidence interval on 3 values (heavy tails) matches scipy
5. skew and kurtosis on the smallest allowed samples; constant data refused
6. regression stays exact with values near a billion
7. median with duplicates, even and odd counts, blanks
8. 100,000-point correlation is exactly 1 for y = x + constant, and fast
9. A/B test with zero conversions in one arm; all-success refused
10. constant data in histogram and a single-row describe do not crash

## Forecasting and time

1. trend with 2 points is exact; 1 point refused
2. seasonal needs two full seasons: 2p works, 2p-1 refused
3. seasonal on noiseless monthly data is within 5% for a full year
4. rolling_std window equal to the data, and bigger than the data
5. ema with span 1 is the series itself
6. percent change after a zero is blank; after a negative is computed
7. add_months across leap days and negatives
8. days between: negative, zero, over a century
9. the same day written five ways gives the same period
10. compound with -50% halves each period; -100% refused

## Data engineering

1. 300,000 rows: group and join are exact and finish in under 25 seconds
2. join with repeated keys on the right: first match, no extra rows
3. unique over several columns with blanks
4. sorting is stable: ties keep their original order
5. SQLite column mixing numbers and text: no crash, no value changed
6. Excel limits are reported, never silently truncated (cell length, column count)
7. JSON nested 5,000 levels deep gives a message, not a crash
8. six jobs started at once: one runs, the others are told to wait
9. saving onto a folder name is a clear error and leaves nothing behind
10. a 1 MB text cell survives CSV, JSON, JSON lines and SQLite exactly

## Machine learning

1. 5 classes: tree, forest and k-nearest all above 97%; confusion counts add to n
2. 1% positives: the baseline has 99% accuracy and F1 of 0 (so accuracy alone must not be trusted)
3. perfectly repeated columns are refused with advice
4. separable classes: refused with advice, then solved with a penalty
5. constant features and fewer distinct points than groups do not crash
6. a target with one value: a tree predicts it, logistic refuses
7. R-squared against constant actuals is refused; perfect guesses give RMSE 0
8. predicting with a missing or blank column names the column
9. split_data with duplicate rows: sizes add up, same seed same split
10. leave-one-out cross-validation works, too many folds refused, results repeat

## APIs and reliability

1. a server that hangs up mid-answer gives a plain message, never a traceback
2. 429 Too Many Requests is retried and then succeeds
3. a redirect loop ends with a message
4. NaN inside JSON becomes a blank, so it cannot poison a total
5. a password inside the address is never shown in the error
6. a reply in Latin-1 is read without a crash
7. a reply with a byte-order mark and a 20-digit number stays exact
8. emoji and accents arrive exactly in a posted message
9. the alert address being down does not hide the real error
10. an empty reply (204) is an empty value, not a crash

## Language core

1. recursion: depth 250 works, depth 400 stops with a message
2. a 5,000-line program loads and runs in under 5 seconds
3. # inside text and a comment after text
4. accented names give a message, not a crash
5. tab indentation works; a bad dedent is explained
6. numbers too big for a float: a message, not inf or a crash
7. booleans and numbers are never silently equal
8. a variable may share a name with a function
9. changing a list inside a loop over it terminates
10. 20 nested function calls and a loop of 100,000 steps stay exact

# Round 3: stability and safety (21 checks)

`python tests/challenge_suite_3.py`. **21 of 21 pass.** Random testing (thousands of random programs, expressions and strings), crash recovery (killing a job mid-write) and hostile input.


## Random testing

1. 3,000 random whole-number expressions equal Python exactly; 1,000 divisions agree
2. 1,500 random true/false expressions equal Python
3. 3,000 garbage programs end in a plain message, never a crash
4. 5,000 random strings through date, number, trim, title, digits never crash
5. 300,000-character adversarial strings are processed in under a second each (no regex slowdown)
6. random unicode text survives CSV, Excel, JSON, JSON lines and SQLite (20 random tables)
7. 300 random messy tables: group, sort and unique follow the documented rules

## Crashes and recovery

1. killing a job (SIGKILL) while it is writing never damages the existing file
2. after a killed run, the stale lock is ignored once it is old; a fresh job runs fine
3. Ctrl+C style interrupt stops cleanly: exit code 130 or 1, lock removed, no traceback
4. a state file damaged by a crash is ignored, not fatal
5. memory limit: a job that eats memory stops with a message

## Safe modes and hostile input

1. --sandbox: .., absolute paths and symbolic links out of the folder are blocked; inside works
2. --offline blocks every kind of web access
3. --read-only allows reading and blocks saving and remembering
4. the same flags work from the command line, and all three together
5. sql(): VACUUM INTO, PRAGMA, ATTACH and writes are refused and create no files
6. 5,000-digit numbers in CSV, JSON, code and ask() do not crash
7. 20,000 nested brackets give a message, not a crash
8. data cannot forge log lines or change what a terminal does
9. --debug shows the technical trace; without it the user sees a short message


## Current verification summary (Plain 1.11.0)

- Challenge suite 1: 90/90 passed.
- Challenge suite 2: 90/90 passed.
- Challenge suite 3: 21/21 passed.
- Total: 201 challenge checks.
- Unit-test suite: 197 tests, verified by test class in the 1.11.0 review.
- Reference audit: 6,244/6,244 under the documented `rolling_std` validation tolerance; see `ACCURACY.md`.
