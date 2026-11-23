"""Optional check: compares Plain against numpy, scipy and pandas. Needs: pip install numpy scipy pandas
Run from the project folder:  python tests/validate_against_scipy.py"""
import os, sys, random, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import plain, numpy as np, pandas as pd
from scipy import stats
from scipy.stats import norm as N

def run(src):
    out = []
    it = plain.Interpreter(src, write=out.append, retry_wait=0); it.run(); return out, it
def val(expr, **vars):
    it = plain.Interpreter("set r to " + expr, write=lambda x: None)
    for k, v in vars.items(): it.globals.vars[k] = v
    it.run(); return it.globals.vars["r"]
random.seed(7); np.random.seed(7)
xs = [random.gauss(0.001, 0.02) for _ in range(250)]
ys = [0.6 * x + random.gauss(0, 0.01) for x in xs]
px = list(np.cumprod([100] + [1 + x for x in xs[:-1]]))
bad = []
def chk(name, got, want, tol=1e-8):
    ok = (abs(got - want) <= tol * max(1, abs(want))) if not isinstance(want, str) else got == want
    if not ok: bad.append((name, got, want))
    print(("ok  " if ok else "FAIL"), name, got, want)

chk("median", val("median(a)", a=xs), float(np.median(xs)))
chk("variance", val("variance(a)", a=xs), float(np.var(xs, ddof=1)))
chk("stdev", val("stdev(a)", a=xs), float(np.std(xs, ddof=1)))
for p in (0, 5, 50, 95, 100): chk("percentile %d" % p, val("percentile(a, %d)" % p, a=xs), float(np.percentile(xs, p)))
chk("correlation", val("correlation(a, b)", a=xs, b=ys), float(np.corrcoef(xs, ys)[0, 1]))
chk("covariance", val("covariance(a, b)", a=xs, b=ys), float(np.cov(xs, ys)[0, 1]))
lr = stats.linregress(xs, ys); g = val("regress(a, b)", a=xs, b=ys)
chk("slope", g["slope"], lr.slope); chk("intercept", g["intercept"], lr.intercept); chk("r2", g["r2"], lr.rvalue ** 2)
chk("skewness", val("skewness(a)", a=xs), float(stats.skew(xs, bias=False)))
chk("kurtosis", val("kurtosis(a)", a=xs), float(stats.kurtosis(xs, bias=False)))
s = pd.Series(px)
def cmp_list(name, got, want, tol=1e-8):
    pairs = [(g, w) for g, w in zip(got, want) if not (g == "" and (w != w))]
    ok = len(got) == len(want) and all((abs(g - w) <= tol * max(1, abs(w))) for g, w in pairs if g != "") and all(g != "" or w != w for g, w in zip(got, want))
    if not ok: bad.append((name,))
    print(("ok  " if ok else "FAIL"), name)
cmp_list("pct_change", val("pct_change(a)", a=px), list(s.pct_change()))
cmp_list("diff", val("diff(a)", a=px), list(s.diff()))
cmp_list("log_returns", val("log_returns(a)", a=px), list(np.log(s).diff()))
cmp_list("cumsum", val("cumsum(a)", a=px), list(s.cumsum()))
cmp_list("rolling_avg", val("rolling_avg(a, 20)", a=px), list(s.rolling(20).mean()))
cmp_list("rolling_sum", val("rolling_sum(a, 7)", a=px), list(s.rolling(7).sum()))
cmp_list("rolling_std", val("rolling_std(a, 20)", a=px), list(s.rolling(20).std()))
cmp_list("ema", val("ema(a, 10)", a=px), list(s.ewm(span=10, adjust=False).mean()))
cmp_list("smooth", val("smooth(a, 0.3)", a=px), list(s.ewm(alpha=0.3, adjust=False).mean()))
cmp_list("lag", val("lag(a, 3)", a=px), list(s.shift(3)))
cmp_list("drawdown", val("drawdown(a)", a=px), list(s / s.cummax() - 1))
cmp_list("zscore", val("zscore(a)", a=xs), list((pd.Series(xs) - np.mean(xs)) / np.std(xs, ddof=1)))
chk("volatility", val("volatility(a, 252)", a=xs), float(np.std(xs, ddof=1) * math.sqrt(252)))
chk("sharpe", val("sharpe(a, 0.0001, 252)", a=xs), float((np.mean(xs) - 0.0001) / np.std(xs, ddof=1) * math.sqrt(252)))
chk("max_drawdown", val("max_drawdown(a)", a=px), float((s / s.cummax() - 1).min()))
q = np.percentile(xs, 5)
chk("var_hist", val("var_hist(a, 0.95)", a=xs), float(-q))
chk("es_hist", val("es_hist(a, 0.95)", a=xs), float(-np.mean([x for x in xs if x <= q])))
chk("beta", val("beta(a, b)", a=ys, b=xs), float(np.cov(ys, xs)[0, 1] / np.var(xs, ddof=1)))
# valuation: known and independent values
chk("npv", val("npv(0.1, a)", a=[-1000, 300, 400, 500, 600]), sum(c / 1.1 ** t for t, c in enumerate([-1000, 300, 400, 500, 600])))
chk("irr simple", val("irr(a)", a=[-100, 110]), 0.1)
from scipy.optimize import brentq
cf = [-1000, 300, 420, 680]
chk("irr", val("irr(a)", a=cf), brentq(lambda r: sum(c / (1 + r) ** t for t, c in enumerate(cf)), -0.5, 5), 1e-9)
dates = ["2008-01-01", "2008-03-01", "2008-10-30", "2009-02-15", "2009-04-01"]; fl = [-10000, 2750, 4250, 3250, 2750]
chk("xirr (Excel docs 0.373362535)", val("xirr(a, d)", a=fl, d=dates), 0.373362535, 1e-7)
chk("xnpv (Excel docs 2086.647602)", val("xnpv(0.09, a, d)", a=fl, d=dates), 2086.647602, 1e-8)
chk("pmt 200k 5% 30y", val("pmt(0.05 / 12, 360, 200000)"), 1073.6432460242797, 1e-9)
chk("fv", val("fv(1000, 0.05, 10)"), 1628.894626777442); chk("pv", val("pv(1628.894626777442, 0.05, 10)"), 1000.0)
chk("cagr", val("cagr(100, 200, 5)"), 2 ** 0.2 - 1)
chk("payback", val("payback(a)", a=[-1000, 400, 400, 400]), 2.5); chk("payback never", val("payback(a)", a=[-1000, 100, 100]), "")
am = val("amortize(10000, 0.01, 12)")
chk("amortize last balance", am[-1]["balance"], 0, 1e-9); chk("amortize interest sums", sum(r["interest"] for r in am), 12 * am[0]["payment"] - 10000, 1e-9)
# Black-Scholes: known textbook values and scipy-based independent formula; put-call parity
b = val('bs("call", 100, 100, 1, 0.05, 0.2)')
for k, w in {"price": 10.4506, "delta": 0.6368, "gamma": 0.018762, "vega": 37.524, "theta": -6.4140, "rho": 53.2325}.items(): chk("bs call " + k, b[k], w, 2e-4)
p = val('bs("put", 100, 100, 1, 0.05, 0.2)'); chk("bs put price", p["price"], 5.5735, 2e-4)
chk("put-call parity", b["price"] - p["price"], 100 - 100 * math.exp(-0.05), 1e-9)
d1 = (math.log(95 / 100) + (0.03 + 0.5 * 0.3 ** 2) * 0.5) / (0.3 * math.sqrt(0.5)); d2 = d1 - 0.3 * math.sqrt(0.5)
chk("bs vs scipy norm", val('bs("call", 95, 100, 0.5, 0.03, 0.3)')["price"], 95 * N.cdf(d1) - 100 * math.exp(-0.015) * N.cdf(d2), 1e-9)
chk("implied_vol", val('implied_vol("call", %r, 100, 100, 1, 0.05)' % b["price"]), 0.2, 1e-6)
# forecasting
chk("trend", val("trend(a, 2)", a=[10, 12, 14, 16])[1], 20.0)
t = list(range(1, 25)); sv = [(100 + 5 * i) * [0.8, 1.0, 1.3, 0.9][(i - 1) % 4] for i in t]
f = val("seasonal(a, 4, 4)", a=sv); true = [(100 + 5 * i) * [0.8, 1.0, 1.3, 0.9][(i - 1) % 4] for i in range(25, 29)]
ok = all(abs(x - y) / y < 0.03 for x, y in zip(f, true)); print("ok  " if ok else "FAIL", "seasonal within 3%", [round(x) for x in f], [round(x) for x in true]); bad += [] if ok else [("seasonal",)]
chk("compound", val("compound(100, 0.1, 3)")[2], 133.1)
chk("allocate sums", sum(val("allocate(100, [1,1,1], 2)")), 100.0)
print(val("allocate(100, [1,1,1], 2)"))
# dates / pivot
chk("add_months clamp", val('add_months("2024-01-31", 1)'), "2024-02-29"); chk("month_end", val('month_end("2023-02-10")'), "2023-02-28")
chk("period q", val('period("2024-05-17", "quarter")'), "2024-Q2"); chk("days_between", val('days_between("2024-01-01", "2024-03-01")'), 60)
print("FAILURES:", bad)
