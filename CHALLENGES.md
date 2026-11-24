# The 90 challenges

`python tests/challenge_suite.py` runs 90 hard problems (9 domains x 10) whose correct answers are known **independently of Plain**: textbook values, exact fractions, brute-force recomputation, conservation rules (totals must add up, nothing may be lost) and published reference results.

**Result: 90 of 90 pass.**

**What this does and does not show.** It shows Plain gets these hard cases right. It does not show that Plain can do anything other tools cannot: Python, R, Excel and SQL can solve every one of these too, and no test can prove 100% accuracy on every possible input. The honest claim is: correct on 90 hard problems, 6,244 random and real-data checks and 143 unit tests, with failures reported in plain words instead of wrong numbers.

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
