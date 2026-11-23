# Finance, FP&A and quantitative analysis in Plain

Everything here is a function you call like `npv(0.1, flows)`. Lists usually come from a table column: `amount of sales`.
All results are ordinary numbers. Blank cells are skipped in statistics and kept as blanks in lists that line up with rows.

Plain is an analysis tool. It uses floating point numbers, not exact decimals, so round money with `round(x, 2)`.
Nothing it prints is financial or investment advice, and risk and option figures depend entirely on the data and assumptions you give.

## Making results line up with your table

Functions that return one value per row are used with `column(...)`:

```
load sales from "revenue.csv"
set rolling3 of sales to column(rolling_avg(revenue of sales, 3))
set prior_year of sales to column(lag(revenue of sales, 12))
set yoy of sales to revenue / prior_year - 1 where prior_year > 0
```

Build a new table from lists with `table(["month", "forecast"], months, values)`.

## FP&A

| Need | How |
|---|---|
| Budget versus actual | `join actuals with budget by month, department, account`, then `set variance of actuals to amount - budget_amount` |
| Variance % without dividing by zero | `set pct of t to variance / budget where budget > 0` |
| Flag exceptions | `set status of t to "OVER" where pct > 0.1` |
| Totals by department and month | `group t by department, month into report` |
| Months across the top | `set m of t to month_name(month)` then `pivot(t, "department", "m", "amount")` (adds a `total` column; missing cells are 0) |
| Year over year | `column(lag(x of t, 12))` then divide |
| Moving average, running total | `rolling_avg(x, 3)`, `rolling_sum(x, 12)`, `cumsum(x)` |
| Fiscal periods | `period(date, "month" or "quarter" or "year")`, `add_months`, `month_end`, `days_between` |
| Split a cost across teams | `allocate(100000, [5, 3, 2], 2)`. The parts always add up to the total |
| Format for reports | `format(1234567.8, 0)` is `1,234,568`, `percent(0.1234, 1)` is `12.3%` |

## Valuation and loans

| Function | Meaning |
|---|---|
| `npv(rate, flows)` | Net present value. **The first cash flow is today (period 0) and is not discounted.** Excel's `NPV` discounts the first one, so add the first flow separately when comparing |
| `irr(flows)` | Internal rate of return. Needs at least one negative and one positive flow. If several rates work, it returns the lowest between -99% and 10,000% |
| `xnpv(rate, flows, dates)`, `xirr(flows, dates)` | Same with dates. Years are days divided by 365, measured from the first date. Matches Excel |
| `pmt(rate_per_period, periods, principal)` | Payment per period, as a positive number |
| `fv(amount, rate, periods)`, `pv(amount, rate, periods)` | One lump sum grown or discounted |
| `cagr(begin, end, years)` | Compound annual growth rate |
| `payback(flows)` | Periods until the running total reaches zero, with a fraction. Blank if it never does |
| `amortize(principal, rate_per_period, periods)` | A table: `period payment interest principal balance` |

Rates are fractions: `0.065` is 6.5%. For a monthly loan at 6.5% a year use `0.065 / 12`.

## Statistics

`median`, `variance` and `stdev` (sample, divide by n-1), `percentile(list, 0 to 100)` (interpolated, like Excel's `PERCENTILE.INC`),
`correlation(a, b)`, `covariance(a, b)` (sample), `skewness`, `kurtosis` (excess; both use the sample formulas that Excel and scipy use with `bias=False`),
`zscore(list)`, and `regress(x, y)` which gives a row: `slope of fit`, `intercept of fit`, `r2 of fit`, `n of fit`.

## Returns and risk

| Function | Meaning |
|---|---|
| `pct_change(prices)`, `log_returns(prices)`, `diff(x)` | One value per row, blank for the first |
| `drawdown(prices)` | Each value relative to the highest so far, zero or negative |
| `max_drawdown(prices)` | The worst of those, such as `-0.235` |
| `volatility(returns, periods_per_year)` | Standard deviation scaled by the square root of the periods per year |
| `sharpe(returns, risk_free_per_period, periods_per_year)` | (average - risk free) / standard deviation, scaled by the square root of the periods per year |
| `var_hist(returns, 0.95)` | Historical value at risk, shown as a **positive loss** (0.026 means a 2.6% loss) |
| `es_hist(returns, 0.95)` | Expected shortfall: the average loss on the worst days at or beyond that cutoff, also positive |
| `beta(asset_returns, market_returns)` | Covariance with the market divided by the market's variance |

## Options

`bs(kind, spot, strike, years, rate, volatility)` returns a row with `price delta gamma vega theta rho` using Black-Scholes without dividends.
`kind` is `"call"` or `"put"`. Rates and volatility are fractions. Vega is for a change of 1.00 in volatility (divide by 100 for one point).
Theta is per year (divide by 365 for per day). `implied_vol(kind, price, spot, strike, years, rate)` finds the volatility that gives a market price.

## Forecasting

| Function | Meaning |
|---|---|
| `trend(values, n)` | The next n values on a straight line fitted to the history |
| `seasonal(values, season_length, n)` | Straight-line trend multiplied by seasonal factors (12 for months, 4 for quarters). Needs two full seasons of positive values |
| `smooth(values, alpha)`, `ema(values, span)` | Exponential smoothing, one value per row |
| `compound(start, rate, n)` | n values growing at a fixed rate |

These are simple, transparent methods for planning. They are not a substitute for judgment about what will change.

## Simulation

`seed(42)` makes random draws repeatable. `normal(mean, spread)` draws from a normal distribution. Use loops and `percentile` / `median`
to summarise (see `examples/risk_report.plain`).

## What is not included

No matrix algebra, portfolio optimisation, multi-variable regression, bond duration, yield curves, American options or dividends,
currency conversion tables, or consolidation of multiple entities. For those use a specialised library or database.
The functions are checked against numpy, scipy and pandas, Excel's documented examples and textbook option values
(`tests/validate_against_scipy.py`), but check any figure that matters to you with a second method.
