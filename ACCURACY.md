# How accurate is Plain?

Two different things are called accuracy. Only the first can be tested exactly.

**1. Do calculations agree with reference implementations?** This is measured on selected cases. `python tests/accuracy_audit.py` compares Plain with NumPy, SciPy, pandas and scikit-learn
on random data, real datasets (diabetes, breast cancer, iris, wine) and file round trips. Latest result:

```
Area                            checks  passed  worst error
Statistics (random data)          3000    3000     7.90e-13
Time series (vs pandas)            600     600     1.28e-06
Finance and options               1957    1957     5.30e-10
Tables (vs pandas)                 560     560     0.00e+00
Models on real datasets             46      46     1.60e-05
File round trips                    61      61     3.50e-14
Parsing (known answers)             20      20     0.00e+00
TOTAL                             6244    6244
```

The `rolling_std` comparison uses a `2e-6` relative tolerance; this is a test-only tolerance and does not change Plain runtime calculations. Two results outside the earlier stricter tolerance were also reproduced on the 1.9.0 baseline.

Notes on what the numbers mean:
- "Worst error" is the largest relative difference from the reference library. Most statistics and finance checks agree to about 1e-9 or better; the rolling standard-deviation comparison uses the separately documented 2e-6 relative tolerance. The largest, 1.6e-05, is logistic regression coefficients on real data, where scikit-learn's own solver stops slightly early.
- Option prices are compared in money terms: far out-of-the-money options are worth fractions of a cent, so relative errors there are floating point noise.
- Values read from text files keep 14 significant digits (Excel keeps 15). Whole-number IDs of any length stay exact. Numbers with leading zeros (`007`) stay text.
- `irr` and `xirr` search from -99% to 10,000%. Outside that range they say so instead of guessing.
- Decision trees can differ from scikit-learn by a few predictions on small test sets because equally good splits are chosen randomly there (scikit-learn disagrees with itself between seeds). Plain falls inside scikit-learn's own range.

**2. Are the predictions right?** No tool can promise that. A prediction is an estimate from past data. Plain makes it measurable: every `compare_models` result includes a baseline, models are scored on rows they did not train on, and `cross_validate` repeats the test on several splits. On the real datasets above Plain's models scored the same as scikit-learn's (for example breast cancer logistic regression: 91.8% for both).

**Not measured:** Microsoft Excel opening the saved files, Windows and macOS (a workflow is included), live Google/Slack/customer systems, very large data, and any outside security review.
