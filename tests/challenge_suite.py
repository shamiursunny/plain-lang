"""90 hard problems with known answers (9 domains x 10). Ground truth comes from textbook values, exact fractions,
brute-force recomputation and conservation rules, not from Plain itself.
Run from the project folder:  python tests/challenge_suite.py      (needs numpy, scipy, scikit-learn, openpyxl)"""
import os, sys, math, random, json, shutil, tempfile, subprocess, threading, http.server, datetime, warnings, time
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
warnings.filterwarnings("ignore")
import numpy as np
from scipy import optimize, stats
from sklearn import datasets, neighbors, preprocessing, metrics
import plain

CH = []
def ch(domain, name):
    def deco(fn): CH.append((domain, name, fn)); return fn
    return deco
def val(expr, **names):
    it = plain.Interpreter("set r to " + expr, write=lambda x: None); it.globals.vars.update(names); it.run(); return it.globals.vars["r"]
class Work:
    def __init__(self): self.dir = tempfile.mkdtemp()
    def put(self, name, text): open(os.path.join(self.dir, name), "w", encoding="utf-8", newline="").write(text); return name
    def run(self, src, **names):
        out = []; it = plain.Interpreter(src, write=out.append, base_dir=self.dir, logger=lambda m: None, retry_wait=0, test=names.pop("_test", False))
        it.globals.vars.update(names); it.run(); self.out, self.it = out, it; return it.globals.vars
    def __enter__(self): return self
    def __exit__(self, *a): shutil.rmtree(self.dir, ignore_errors=True)
def near(a, b, tol=1e-9): assert abs(a - b) <= tol * max(1.0, abs(b)), "%r != %r" % (a, b)
rng = np.random.default_rng(99); rnd = random.Random(99)

# ================================================================ 1. messy data cleaning
D = "1 Data cleaning"
@ch(D, "dates in 9 formats, leap day valid, 2023-02-29 refused")
def _():
    for t, w in (("2024-03-05", "2024-03-05"), ("03/15/2024", "2024-03-15"), ("25/12/2024", "2024-12-25"), ("15 March 2024", "2024-03-15"), ("Mar 5, 2024", "2024-03-05"), ("2024-03-05T10:30:00", "2024-03-05"), ("5.3.2024", "2024-03-05"), ("20240305", "2024-03-05"), ("2/29/2024", "2024-02-29"), ("2/29/2023", "")):
        assert val("date(t)", t=t) == w, t
@ch(D, "money text: $1,200.50  (50.00)  euro 2,000  1,234; refuses 1,5")
def _():
    for t, w in (("$1,200.50", 1200.5), ("(50.00)", -50), ("\u20ac2,000", 2000), ("1,234", 1234)): assert val("number(t)", t=t) == w, t
    assert val("number(t, -1)", t="1,5") == -1
@ch(D, "leading zeros (zip codes, IDs) never destroyed")
def _():
    with Work() as w:
        w.put("z.csv", "zip,id\n01234,007\n90210,10\n"); v = w.run('load t from "z.csv"\nsave t to "o.csv"\nload u from "o.csv"')
        assert v["u"] == [{"zip": "01234", "id": "007"}, {"zip": 90210, "id": 10}]
@ch(D, "600 rows with 200 hidden duplicates (case, spaces): exactly 400 survive, 200 kept as proof")
def _():
    with Work() as w:
        base = ["user%d@x.com" % i for i in range(400)]; rows = base + [rnd.choice(base).upper() + rnd.choice(["", " ", "  "]) for _ in range(200)]; rnd.shuffle(rows)
        w.put("e.csv", "email\n" + "\n".join(rows) + "\n")
        v = w.run('load t from "e.csv"\nset email of t to lower(trim(email))\nunique t by email'); assert len(v["t"]) == 400 and len(v["removed"]) == 200
@ch(D, "phone numbers in 5 styles reduce to the same digits")
def _():
    got = {val("digits(t)", t=t) for t in ("(555) 123-4567", "555.123.4567", "555 123 4567", "555-123-4567", "5551234567")}; assert got == {"5551234567"}
@ch(D, "messy headers: spaces, keywords, repeats, leading digit")
def _():
    with Work() as w:
        w.put("h.csv", " Customer ID ,To,Group,Customer ID,2024 Sales\n1,2,3,4,5\n"); v = w.run('load t from "h.csv"')
        assert list(v["t"][0]) == ["customer_id", "to_", "group_", "customer_id_2", "c_2024_sales"]
@ch(D, "unicode, emoji, quotes, commas, line breaks survive CSV/Excel/JSON/SQLite")
def _():
    rows = [{"id": i, "w": s} for i, s in enumerate(["caf\u00e9", "\u4e2d\u6587", "line\nbreak", 'say "hi"', "a,b;c", "O'Brien", "emoji \U0001F600", "  spaced  "])]
    with Work() as w:
        for ext in ("csv", "xlsx", "json", "jsonl", "db#t"): assert w.run('save t to "f.%s"\nload u from "f.%s"' % (ext, ext), t=rows)["u"] == rows, ext
@ch(D, "comma, semicolon, tab and pipe files give the identical table")
def _():
    with Work() as w:
        tabs = []
        for d in (",", ";", "\t", "|"): w.put("f.csv", "a%sb%sc\n1%s2%sx\n3%s4%sy\n" % ((d,) * 6)); tabs.append(w.run('load t from "f.csv"')["t"])
        assert all(t == tabs[0] for t in tabs) and tabs[0][1] == {"a": 3, "b": 4, "c": "y"}
@ch(D, "blank cells: skipped by sum, never bigger or smaller than a number")
def _():
    assert val("sum(a)", a=["", 5, "", 7]) == 12 and val('"" > 5') is False and val('"" < 5') is False
@ch(D, "text starting with = or @ cannot become a spreadsheet formula")
def _():
    with Work() as w:
        w.run('save t to "o.csv"', t=[{"x": "=1+1"}, {"x": "@SUM(A1)"}, {"x": "-5"}]); txt = open(os.path.join(w.dir, "o.csv"), encoding="utf-8-sig").read().split()
        assert txt[1:] == ["'=1+1", "'@SUM(A1)", "-5"]

# ================================================================ 2. finance and FP&A
D = "2 Finance and FP&A"
@ch(D, "NPV equals exact fraction arithmetic")
def _():
    cf = [-1000, 300, 400, 500, 600]; exact = sum(Fraction(c) / Fraction(11, 10) ** t for t, c in enumerate(cf)); near(val("npv(0.1, a)", a=cf), float(exact), 1e-12)
@ch(D, "IRR: known answers, and NPV at that rate is zero (200 random projects)")
def _():
    near(val("irr(a)", a=[-100, 110]), 0.1, 1e-12); near(val("irr(a)", a=[-100, 50, 50, 50]), 0.2337519, 1e-6)
    for _ in range(200):
        cf = [-float(rnd.randint(500, 5000))] + [float(rnd.randint(50, 1500)) for _ in range(rnd.randint(3, 10))]
        if sum(cf[1:]) > -cf[0]: r = val("irr(a)", a=cf); assert abs(sum(c / (1 + r) ** t for t, c in enumerate(cf))) < 1e-6
@ch(D, "XIRR and XNPV reproduce the worked example in Microsoft's documentation")
def _():
    d = ["2008-01-01", "2008-03-01", "2008-10-30", "2009-02-15", "2009-04-01"]; f = [-10000, 2750, 4250, 3250, 2750]
    near(val("xirr(a, d)", a=f, d=d), 0.373362535, 1e-7); near(val("xnpv(0.09, a, d)", a=f, d=d), 2086.647602, 1e-8)
@ch(D, "30-year $200,000 mortgage at 5%: payment 1,073.64, lifetime interest 186,511.57")
def _():
    pay = val("pmt(0.05 / 12, 360, 200000)"); assert round(pay, 2) == 1073.64; assert round(pay * 360 - 200000, 2) == 186511.57 or abs(round(pay, 2) * 360 - 200000 - 186511.57) < 1
@ch(D, "100 random loans: schedule ends at zero and repays exactly the principal")
def _():
    for _ in range(100):
        p, r, n = float(rnd.randint(1000, 900000)), rnd.uniform(0.001, 0.02), rnd.randint(6, 360); s = val("amortize(%r, %r, %d)" % (p, r, n))
        assert abs(s[-1]["balance"]) < 1e-6 and abs(sum(x["principal"] for x in s) - p) < 1e-6 * p
@ch(D, "allocate: 300 random splits in cents always add up to the cent")
def _():
    for _ in range(300):
        cents = rnd.randint(1, 10 ** 9); wts = [rnd.randint(0, 50) for _ in range(rnd.randint(2, 9))]
        if sum(wts) == 0: continue
        parts = val("allocate(%r, w, 2)" % (cents / 100), w=wts); assert sum(round(p * 100) for p in parts) == cents
@ch(D, "budget vs actual with missing lines: every variance matches brute force")
def _():
    keys = [(m, d, a) for m in range(1, 13) for d in "ABC" for a in ("pay", "sw", "trav")]
    bud = {k: round(rnd.uniform(100, 9000), 2) for k in keys if rnd.random() < 0.9}; act = {k: round(rnd.uniform(100, 9000), 2) for k in keys if rnd.random() < 0.9}
    B = [dict(month=k[0], department=k[1], account=k[2], budget=v) for k, v in bud.items()]; A = [dict(month=k[0], department=k[1], account=k[2], amount=v) for k, v in act.items()]
    with Work() as w:
        v = w.run('join A with B by month, department, account\nset budget of A to number(budget, 0)\nset variance of A to amount - budget', A=A, B=B)
        for r in v["A"]: near(r["variance"], act[(r["month"], r["department"], r["account"])] - bud.get((r["month"], r["department"], r["account"]), 0), 1e-12)
        assert len(v["A"]) == len(act)
@ch(D, "CAGR 100 to 200 over 5 years is 14.8698%")
def _(): near(val("cagr(100, 200, 5)"), 0.148698355, 1e-8)
@ch(D, "payback period 2.5 years; never-paid-back is blank")
def _(): assert val("payback(a)", a=[-1000, 400, 400, 400]) == 2.5 and val("payback(a)", a=[-1000, 100, 100]) == ""
@ch(D, "pivot and group totals both equal the grand total (20,000 rows)")
def _():
    rows = [dict(g=rnd.choice("abcde"), h=rnd.choice("xyz"), v=round(rnd.uniform(-500, 5000), 2)) for _ in range(20000)]; total = sum(r["v"] for r in rows)
    with Work() as w:
        v = w.run('set p to pivot(t, "g", "h", "v")\ngroup t by g, h into q', t=rows)
        near(sum(r["total"] for r in v["p"]), total, 1e-9); near(sum(r["v"] for r in v["q"]), total, 1e-9)

# ================================================================ 3. quant and risk
D = "3 Quant and risk"
@ch(D, "Black-Scholes textbook values (call 10.4506, put 5.5735, delta 0.6368)")
def _():
    c, p = val('bs("call", 100, 100, 1, 0.05, 0.2)'), val('bs("put", 100, 100, 1, 0.05, 0.2)')
    for k, w in {"price": 10.4506, "delta": 0.6368, "gamma": 0.018762, "vega": 37.524, "theta": -6.4140, "rho": 53.2325}.items(): near(c[k], w, 2e-4)
    near(p["price"], 5.5735, 2e-4)
@ch(D, "put-call parity on 500 random options")
def _():
    for _ in range(500):
        S, K, T, r, s = rnd.uniform(20, 200), rnd.uniform(20, 200), rnd.uniform(0.05, 3), rnd.uniform(0, 0.08), rnd.uniform(0.05, 0.8)
        c, p = val('bs("call", %r, %r, %r, %r, %r)' % (S, K, T, r, s)), val('bs("put", %r, %r, %r, %r, %r)' % (S, K, T, r, s)); assert abs(c["price"] - p["price"] - (S - K * math.exp(-r * T))) < 1e-8
@ch(D, "implied volatility recovers the volatility that made the price (200 random)")
def _():
    n = 0
    for _ in range(200):
        S, K, T, r, s = rnd.uniform(50, 150), rnd.uniform(70, 130), rnd.uniform(0.2, 2), rnd.uniform(0, 0.06), rnd.uniform(0.1, 0.7); c = val('bs("call", %r, %r, %r, %r, %r)' % (S, K, T, r, s))
        if c["vega"] > 1: assert abs(val('implied_vol("call", %r, %r, %r, %r, %r, %r)' % (c["price"], S, K, T, r, 0) if False else 'implied_vol("call", %r, %r, %r, %r, %r)' % (c["price"], S, K, T, r)) - s) < 1e-5; n += 1
    assert n > 100
@ch(D, "every Greek matches a finite-difference check")
def _():
    S, K, T, r, s, h = 100.0, 95.0, 0.75, 0.03, 0.3, 1e-4; f = lambda S=S, T=T, r=r, s=s: val('bs("call", %r, %r, %r, %r, %r)' % (S, K, T, r, s))["price"]; g = val('bs("call", 100, 95, 0.75, 0.03, 0.3)')
    near(g["delta"], (f(S=S + h) - f(S=S - h)) / (2 * h), 1e-6); near(g["gamma"], (f(S=S + h) - 2 * f() + f(S=S - h)) / h ** 2, 1e-4)
    near(g["vega"], (f(s=s + h) - f(s=s - h)) / (2 * h), 1e-6); near(g["theta"], -(f(T=T + h) - f(T=T - h)) / (2 * h), 1e-6); near(g["rho"], (f(r=r + h) - f(r=r - h)) / (2 * h), 1e-6)
@ch(D, "VaR and expected shortfall on returns with known percentiles")
def _():
    r = [i / 1000 for i in range(-100, 101)]; near(val("var_hist(a, 0.95)", a=r), 0.09, 1e-12); near(val("es_hist(a, 0.95)", a=r), 0.095, 1e-12)
@ch(D, "max drawdown of 100,120,90,130,65 is exactly -50%")
def _(): assert val("max_drawdown(a)", a=[100, 120, 90, 130, 65]) == -0.5
@ch(D, "Sharpe ratio of 1% and 3% returns is square root of 2")
def _(): near(val("sharpe(a, 0, 1)", a=[0.01, 0.03]), math.sqrt(2), 1e-12)
@ch(D, "beta of an asset moving exactly twice the market is 2")
def _():
    m = [float(v) for v in rng.normal(0, 0.01, 500)]; near(val("beta(a, m)", a=[2 * x for x in m], m=m), 2.0, 1e-12)
@ch(D, "yearly volatility is daily volatility times the square root of 252")
def _():
    r = [float(v) for v in rng.normal(0, 0.01, 300)]; near(val("volatility(a, 252)", a=r) / val("volatility(a, 1)", a=r), math.sqrt(252), 1e-12)
@ch(D, "20,000 simulated draws: right average and spread, and repeatable with a seed")
def _():
    with Work() as w:
        src = 'seed(5)\nset x to []\nrepeat 20000 times\n    add normal(10, 2) to x'; a = w.run(src)["x"]; b = w.run(src)["x"]; assert a == b
        assert abs(np.mean(a) - 10) < 4 * 2 / math.sqrt(20000) and abs(np.std(a, ddof=1) - 2) < 0.04

# ================================================================ 4. statistics
D = "4 Statistics"
AX = [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5]
@ch(D, "Anscombe's quartet: four different shapes, identical fit (slope 0.500, intercept 3.00, r 0.816)")
def _():
    ys = [[8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68], [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74], [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73], [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]]
    xs = [AX, AX, AX, [8] * 7 + [19] + [8] * 3]
    for x, y in zip(xs, ys):
        g = val("regress(x, y)", x=x, y=y); assert abs(g["slope"] - 0.5) < 5e-4 and abs(g["intercept"] - 3.0) < 3e-3 and abs(math.sqrt(g["r2"]) - 0.816) < 1e-3
        near(g["slope"], float(np.polyfit(x, y, 1)[0]), 1e-10)
@ch(D, "Welch t-test matches the exact answer (t 3.7066, p 0.003698)")
def _():
    a, b = [12.1, 11.8, 13.4, 12.9, 14.0, 12.2, 13.1], [10.9, 11.5, 12.0, 11.2, 10.8, 12.3, 11.1, 11.9]; r = val("ttest(a, b)", a=a, b=b); near(r["t"], 3.7065601724279467, 1e-9); near(r["p"], 0.003698283360589753, 1e-7)
@ch(D, "chi-square 2x2 (16.667, p 4.4557e-05)")
def _():
    r = val("chi_square(a, b)", a=["x"] * 40 + ["y"] * 60, b=["u"] * 30 + ["v"] * 10 + ["u"] * 20 + ["v"] * 40); near(r["chi2"], 16.666666666666668, 1e-10); near(r["p"], 4.455709060405612e-05, 1e-6)
@ch(D, "95% confidence interval for [2,4,4,4,5,5,7,9] is 3.2125 to 6.7875")
def _(): r = val("ci_mean(a, 0.95)", a=[2, 4, 4, 4, 5, 5, 7, 9]); near(r["low"], 3.21251208176379, 1e-9); near(r["high"], 6.787487918236209, 1e-9)
@ch(D, "95th percentile of 1..100 is 95.05 (linear interpolation)")
def _(): near(val("percentile(a, 95)", a=list(range(1, 101))), 95.05, 1e-12)
@ch(D, "symmetric data: skew exactly 0, excess kurtosis -1.2")
def _(): near(val("skewness(a)", a=[1, 2, 3, 4, 5]), 0, 1e-12); near(val("kurtosis(a)", a=[1, 2, 3, 4, 5]), -1.2, 1e-12)
@ch(D, "perfect line has correlation 1; a perfect parabola has correlation 0")
def _():
    x = list(range(-5, 6)); near(val("correlation(a, b)", a=x, b=[3 * v + 2 for v in x]), 1, 1e-12); near(val("correlation(a, b)", a=x, b=[v * v for v in x]), 0, 1e-12)
@ch(D, "Simpson's paradox (kidney stones): A wins both groups, B wins overall")
def _():
    rows = [dict(t="A", size="small", n=87, ok=81), dict(t="A", size="large", n=263, ok=192), dict(t="B", size="small", n=270, ok=234), dict(t="B", size="large", n=80, ok=55)]
    with Work() as w:
        v = w.run('group rows by t, size into g\ngroup rows by t into o', rows=rows); g = {(r["t"], r["size"]): r["ok"] / r["n"] for r in v["g"]}; o = {r["t"]: r["ok"] / r["n"] for r in v["o"]}
    assert g[("A", "small")] > g[("B", "small")] and g[("A", "large")] > g[("B", "large")] and o["A"] < o["B"]; near(o["A"], 273 / 350, 1e-12); near(o["B"], 289 / 350, 1e-12)
@ch(D, "A/B test 120/1000 vs 150/1000: z 1.9630, p 0.04964")
def _(): r = val("ab_test(120, 1000, 150, 1000)"); near(r["z"], 1.963049807622355, 1e-9); near(r["p"], 0.04964038686536878, 1e-7)
@ch(D, "variance of 1,000,000,004 / 007 / 013 / 016 is exactly 30 (naive formulas fail here)")
def _(): near(val("variance(a)", a=[1e9 + 4, 1e9 + 7, 1e9 + 13, 1e9 + 16]), 30, 1e-12)

# ================================================================ 5. forecasting and time
D = "5 Forecasting and time"
@ch(D, "a straight-line series is forecast exactly")
def _(): assert val("trend(a, 3)", a=[13 + 3 * t for t in range(12)]) == [49, 52, 55]
@ch(D, "seasonal forecast of a noiseless trend-times-season series is within 3%")
def _():
    s = [0.8, 1.0, 1.3, 0.9]; f = lambda t: (100 + 5 * t) * s[(t - 1) % 4]; got = val("seasonal(a, 4, 8)", a=[f(t) for t in range(1, 25)])
    assert max(abs(g - f(t)) / f(t) for g, t in zip(got, range(25, 33))) < 0.03
@ch(D, "compound growth: 100 at 10% for 5 periods is 161.051")
def _(): near(val("compound(100, 0.1, 5)", )[4], 161.051, 1e-12)
@ch(D, "exponential moving average of 1,2,3 (span 3) is 1, 1.5, 2.25")
def _(): assert val("ema(a, 3)", a=[1, 2, 3]) == [1, 1.5, 2.25]
@ch(D, "rolling average and sum over a window of 3")
def _(): assert val("rolling_avg(a, 3)", a=[1, 2, 3, 4, 5, 6]) == ["", "", 2, 3, 4, 5] and val("rolling_sum(a, 3)", a=[1, 2, 3, 4, 5, 6]) == ["", "", 6, 9, 12, 15]
@ch(D, "percent changes rebuild the original prices")
def _():
    px = [100 * 1.01 ** t * (1 + 0.03 * math.sin(t)) for t in range(60)]; ch_ = val("pct_change(a)", a=px); cur = px[0]
    for x, c in zip(px[1:], ch_[1:]): cur *= 1 + c; assert abs(cur - x) < 1e-9 * x
@ch(D, "drawdown of 100,120,90,130 is 0, 0, -25%, 0")
def _(): assert val("drawdown(a)", a=[100, 120, 90, 130]) == [0, 0, -0.25, 0]
@ch(D, "year over year on 5% annual growth is 5% for every month")
def _():
    s = [100 * 1.05 ** (t // 12) for t in range(36)]; lagged = val("lag(a, 12)", a=s)
    assert all(abs(x / l - 1 - 0.05) < 1e-12 for x, l in zip(s[12:], lagged[12:]))
@ch(D, "month ends and leap years: 2000 and 2024 leap, 2023 and 2100 not; Jan 31 + 1 month")
def _():
    for d, w in (("2000-02-10", "2000-02-29"), ("2024-02-10", "2024-02-29"), ("2023-02-10", "2023-02-28"), ("2100-02-10", "2100-02-28")): assert val("month_end(d)", d=d) == w, d
    assert val('add_months("2024-01-31", 1)') == "2024-02-29" and val('add_months("2023-03-31", -1)') == "2023-02-28"
@ch(D, "quarter boundaries and a leap-year day count")
def _():
    assert [val("period(d, \"quarter\")", d=d) for d in ("2024-03-31", "2024-04-01", "2024-12-31", "2025-01-01")] == ["2024-Q1", "2024-Q2", "2024-Q4", "2025-Q1"]
    assert val('days_between("2024-01-01", "2025-01-01")') == 366 and val('days_between("2023-01-01", "2024-01-01")') == 365

# ================================================================ 6. data engineering
D = "6 Data engineering"
@ch(D, "left join keeps every row and reports the exact number with no match")
def _():
    L = [dict(k=rnd.randint(1, 300), v=i) for i in range(5000)]; Rr = [dict(k=k, name="n%d" % k) for k in range(1, 201)]; miss = sum(1 for r in L if r["k"] > 200)
    with Work() as w:
        w.run("join L with R by k", L=L, R=Rr); v = w.it.globals.vars["L"]; assert len(v) == 5000 and sum(1 for r in v if r["name"] == "") == miss
@ch(D, "group totals add up to the overall total (20,000 rows)")
def _():
    rows = [dict(g=rnd.choice("abcdefgh"), v=round(rnd.uniform(0, 1000), 2)) for _ in range(20000)]
    with Work() as w: v = w.run("group t by g into r", t=rows); near(sum(r["v"] for r in v["r"]), sum(r["v"] for r in rows), 1e-9); assert sum(r["count"] for r in v["r"]) == 20000
@ch(D, "5,000 rows round-trip through SQLite exactly")
def _():
    rows = [dict(id=i, name="n\u00e9%d" % i, amount=round(rnd.uniform(-1e5, 1e5), 2), note="" if i % 7 == 0 else "x") for i in range(5000)]
    with Work() as w: assert w.run('save t to "w.db#t"\nload u from "w.db#t"', t=rows)["u"] == rows
@ch(D, "a failed save never damages the existing file or table")
def _():
    with Work() as w:
        w.put("keep.csv", "a\n1\n"); w.run('load t from "keep.csv"\nsave t to "w.db#t"')
        for bad in ('save 5 to "keep.csv"', 'save t to "w.db#bad name"'):
            try: w.run('load t from "keep.csv"\n' + bad)
            except plain.PlainError: pass
        assert open(os.path.join(w.dir, "keep.csv")).read() == "a\n1\n" and w.run('load u from "w.db#t"')["u"] == [{"a": 1}] and not [f for f in os.listdir(w.dir) if f.endswith(".tmp")]
@ch(D, "running a pipeline twice gives byte-identical outputs")
def _():
    import hashlib
    with Work() as w:
        w.put("o.csv", "id,amount,region\n" + "\n".join("%d,%s,%s" % (i, round(rnd.uniform(1, 99), 2), rnd.choice("WE")) for i in range(500)) + "\n")
        src = 'load o from "o.csv"\ngroup o by region into r\nsave r to "r.csv"\nsave o to "o.xlsx"\nsave o to "w.db#o"\nsave r to "r.json"'; sums = []
        for _ in range(2):
            try: os.remove(os.path.join(w.dir, "w.db"))
            except OSError: pass
            w.run(src); sums.append([hashlib.sha256(open(os.path.join(w.dir, f), "rb").read()).hexdigest() for f in ("r.csv", "r.json")])
        assert sums[0] == sums[1]
@ch(D, "Excel: 100,000 rows written and read back exactly")
def _():
    rows = [dict(id=i, v=round(i * 1.37, 2), s="r%d" % i) for i in range(100000)]
    with Work() as w: assert w.run('save t to "b.xlsx"\nload u from "b.xlsx"', t=rows)["u"] == rows
@ch(D, "unique and keep: nothing is lost (kept + removed = original, as sets)")
def _():
    rows = [dict(k=rnd.randint(1, 800), v=i) for i in range(4000)]
    with Work() as w:
        v = w.run("unique t by k", t=[dict(r) for r in rows]); keep, gone = [r["v"] for r in v["t"]], [r["v"] for r in v["removed"]]
        assert sorted(keep + gone) == list(range(4000)) and len(keep) == len({r["k"] for r in rows}) and keep == sorted(keep)
        v = w.run("keep t where v % 3 = 0", t=[dict(r) for r in rows]); assert len(v["t"]) + len(v["removed"]) == 4000
@ch(D, "20-digit IDs stay exact in CSV, Excel, JSON and SQLite")
def _():
    rows = [dict(id=12345678901234567890, n=1), dict(id=98765432109876543210, n=2)]
    with Work() as w:
        for ext in ("csv", "xlsx", "json", "db#t"):
            back = w.run('save t to "f.%s"\nload u from "f.%s"' % (ext, ext), t=rows)["u"]; assert [int(r["id"]) for r in back] == [r["id"] for r in rows], ext
@ch(D, "a runaway job is stopped by --timeout; a second copy is skipped")
def _():
    with Work() as w:
        w.put("loop.plain", "repeat while true\n    set x to 1\n"); t0 = time.time(); r = subprocess.run([sys.executable, os.path.join(os.path.dirname(plain.__file__), "plain.py"), os.path.join(w.dir, "loop.plain"), "--timeout", "1"], capture_output=True, text=True, timeout=30)
        assert r.returncode == 1 and "time limit" in r.stderr and time.time() - t0 < 10
        w.put("job.plain", "show 1\n"); w.put("job.lock", "x"); assert subprocess.run([sys.executable, os.path.join(os.path.dirname(plain.__file__), "plain.py"), os.path.join(w.dir, "job.plain")], capture_output=True, text=True).returncode == 3
@ch(D, "SQL over tables gives the same answers as brute force")
def _():
    rows = [dict(g=rnd.choice("abc"), v=rnd.randint(1, 100)) for _ in range(3000)]; got = {r["g"]: (r["n"], r["s"], r["mx"]) for r in val('sql("select g, count(*) n, sum(v) s, max(v) mx from t group by g", "t", rows)', rows=rows)}
    for g in "abc": vs = [r["v"] for r in rows if r["g"] == g]; assert got[g] == (len(vs), sum(vs), max(vs))

# ================================================================ 7. machine learning
D = "7 Machine learning"
@ch(D, "XOR: a tree learns it perfectly, a straight-line model cannot")
def _():
    t = [dict(a=a, b=b, y=1 if a != b else 0) for a in (0, 1) for b in (0, 1) for _ in range(25)]
    assert val("accuracy(y of t, predict(fit_tree(t, \"y\", [\"a\", \"b\"], 3), t))", t=t) == 1 and val("accuracy(y of t, predict(fit_logistic(t, \"y\", [\"a\", \"b\"]), t))", t=t) <= 0.6
@ch(D, "linear regression recovers 5 known coefficients exactly from noiseless data")
def _():
    X = rng.normal(0, 1, (200, 5)); beta = [2.5, -1.0, 0.0, 4.2, 0.7]; y = X @ beta + 3.0; t = [dict({"x%d" % (j + 1): float(X[i][j]) for j in range(5)}, y=float(y[i])) for i in range(200)]
    m = val('fit_linear(t, "y", f)', t=t, f=["x%d" % (j + 1) for j in range(5)]); near(m["intercept"], 3.0, 1e-9); [near(c, b, 1e-9) for c, b in zip(m["coefficients"], beta)]; assert m["r2"] == 1
@ch(D, "k-means separates 5 well-separated groups perfectly")
def _():
    X, y = datasets.make_blobs(n_samples=400, centers=5, cluster_std=0.5, random_state=3); t = [dict(x1=float(a), x2=float(b)) for a, b in X]
    m = val('kmeans(t, ["x1","x2"], 5, 1)', t=t); assert metrics.adjusted_rand_score(y, val("predict(m, t)", m=m, t=t)) == 1.0
@ch(D, "nearest neighbours on iris and wine identical to scikit-learn")
def _():
    for ds in (datasets.load_iris(), datasets.load_wine()):
        X, y = ds.data, ds.target; fn = ["f%d" % i for i in range(X.shape[1])]; t = [dict({f: float(X[i][j]) for j, f in enumerate(fn)}, y=int(y[i])) for i in range(len(X))]
        p = val("split_data(t, 0.3, 4)", t=t); tr, te = p["train"], p["test"]; Xtr = np.array([[r[f] for f in fn] for r in tr]); Xte = np.array([[r[f] for f in fn] for r in te]); sc = preprocessing.StandardScaler().fit(Xtr)
        sk = neighbors.KNeighborsClassifier(5).fit(sc.transform(Xtr), [r["y"] for r in tr]); assert val("predict(m, t)", m=val('fit_knn(t, "y", f, 5)', t=tr, f=fn), t=te) == list(sk.predict(sc.transform(Xte)))
@ch(D, "pure noise: a forest memorises training data but scores about 50% on new data")
def _():
    t = [dict(a=float(rng.normal()), b=float(rng.normal()), c=float(rng.normal()), y=int(rng.integers(0, 2))) for _ in range(400)]; p = val("split_data(t, 0.4, 2)", t=t)
    m = val('fit_forest(t, "y", ["a","b","c"], 40, 1, 12)', t=p["train"]); tr = val("accuracy(y of t, predict(m, t))", m=m, t=p["train"]); te = val("accuracy(y of t, predict(m, t))", m=m, t=p["test"]); assert tr > 0.9 and 0.38 <= te <= 0.62
@ch(D, "compare_models always shows a baseline, and on noise nothing beats it by much")
def _():
    t = [dict(a=float(rng.normal()), b=float(rng.normal()), y=rnd.choice(["u", "v"])) for _ in range(300)]; b = val('compare_models(t, "y", ["a","b"], 3)', t=t)
    base = [r for r in b if r["model"].startswith("baseline")][0]["accuracy"]; assert all(r.get("accuracy", 0) - base < 0.12 for r in b)
@ch(D, "same seed gives the identical model, repeatedly")
def _():
    t = [dict(a=float(rng.normal()), b=float(rng.normal())) for _ in range(150)]
    for r in t: r["y"] = "p" if r["a"] + r["b"] > 0 else "n"
    ms = [json.dumps(val('fit_forest(t, "y", ["a","b"], 20, 9)', t=t), sort_keys=True) for _ in range(3)]; assert len(set(ms)) == 1
@ch(D, "AUC is 1 for perfect ranking and about 0.5 for random scores")
def _():
    assert val("auc(a, s, 1)", a=[0, 0, 1, 1], s=[0.1, 0.2, 0.8, 0.9]) == 1; a = [int(v) for v in rng.integers(0, 2, 4000)]; assert abs(val("auc(a, s, 1)", a=a, s=[float(v) for v in rng.random(4000)]) - 0.5) < 0.05
@ch(D, "undefined metrics are blank, not crashes or fake numbers")
def _(): assert val("precision(a, b, 1)", a=[1, 1, 0], b=[0, 0, 0]) == "" and val("recall(a, b, 1)", a=[0, 0], b=[1, 1]) == ""
@ch(D, "a saved model loads back and predicts identically")
def _():
    t = [dict(a=float(rng.normal()), b=float(rng.normal())) for _ in range(120)]
    for r in t: r["y"] = "p" if r["a"] > r["b"] else "n"
    with Work() as w: v = w.run('set m to fit_tree(t, "y", ["a","b"], 4)\nsave m to "m.json"\nset k to json_parse(read_text("m.json"))\nset one to predict(m, t)\nset two to predict(k, t)', t=t); assert v["one"] == v["two"]

# ================================================================ 8. integration and reliability
class Srv:
    def __init__(self, routes):
        self.hits, outer = [], self
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def go(self):
                n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n); outer.hits.append((self.command, self.path, dict(self.headers), body))
                st, hd, pl = routes(self.command, self.path, len(outer.hits)); self.send_response(st); [self.send_header(k, v) for k, v in hd.items()]; self.end_headers(); self.wfile.write(pl)
            do_GET = do_POST = go
        self.h = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); self.url = "http://127.0.0.1:%d" % self.h.server_address[1]; threading.Thread(target=self.h.serve_forever, daemon=True).start()
    def stop(self): self.h.shutdown(); self.h.server_close()
D = "8 APIs and reliability"
def served(routes):
    s = Srv(routes); return s
@ch(D, "two server failures are retried and then succeed (exactly 3 requests)")
def _():
    s = served(lambda m, p, n: (503, {}, b"") if n < 3 else (200, {}, b"a\n1\n"))
    try:
        with Work() as w: assert w.run('load t from "%s/x"' % s.url)["t"] == [{"a": 1}]
        assert len(s.hits) == 3
    finally: s.stop()
@ch(D, "a wrong address (404) fails at once with no retries")
def _():
    s = served(lambda m, p, n: (404, {}, b""))
    try:
        with Work() as w:
            try: w.run('load t from "%s/x"' % s.url); assert False
            except plain.PlainError as e: assert "404" in e.message
        assert len(s.hits) == 1
    finally: s.stop()
@ch(D, "a password goes to the site you named, never to another site after a redirect")
def _():
    other = served(lambda m, p, n: (200, {}, b"a\n1\n")); main = served(lambda m, p, n: (302, {"Location": other.url + "/d"}, b""))
    try:
        with Work() as w: w.run('load t from "%s/a" with "Bearer SECRET"' % main.url)
        assert main.hits[0][2].get("Authorization") == "Bearer SECRET" and "Authorization" not in other.hits[0][2]
    finally: main.stop(); other.stop()
@ch(D, "POST body arrives as exactly the JSON that was sent")
def _():
    s = served(lambda m, p, n: (200, {}, b'{"ok": true}'))
    try:
        with Work() as w: w.run('set r to post("%s/p", d)' % s.url, d=[{"a": 1, "b": "x\u00e9"}]); assert json.loads(s.hits[0][3]) == [{"a": 1, "b": "x\u00e9"}] and w.it.globals.vars["r"] == {"ok": True}
    finally: s.stop()
@ch(D, "deeply nested JSON is navigated correctly")
def _():
    data = {"a": {"b": {"c": [{"d": 7}, {"d": 9}]}}}; s = served(lambda m, p, n: (200, {}, json.dumps(data).encode()))
    try:
        with Work() as w: v = w.run('set r to fetch("%s/x")\nset total to sum(d of c of b of a of r)' % s.url); assert v["total"] == 16
    finally: s.stop()
@ch(D, "paging through an API collects all 47 items, none twice")
def _():
    def routes(m, p, n):
        pg = int(p.split("page=")[1]); items = [{"id": i} for i in range((pg - 1) * 20, min(pg * 20, 47))]; return 200, {}, json.dumps({"items": items, "more": pg * 20 < 47}).encode()
    s = served(routes)
    try:
        with Work() as w:
            v = w.run('set all to []\nset page to 1\nset more to true\nrepeat while more\n    set r to fetch("%s/list?page=" + page)\n    set all to all + items of r\n    set more to more of r\n    set page to page + 1' % s.url)
            assert [r["id"] for r in v["all"]] == list(range(47))
    finally: s.stop()
@ch(D, "keys in web addresses never appear in errors or logs")
def _():
    with Work() as w:
        logs = []; it = plain.Interpreter('load t from "http://127.0.0.1:1/x?api_key=TOPSECRET"', logger=logs.append, retry_wait=0, base_dir=w.dir)
        try: it.run(); assert False
        except plain.PlainError as e: assert "TOPSECRET" not in e.message
        assert not any("TOPSECRET" in m for m in logs)
@ch(D, "a failing job sends an alert naming the line and the reason")
def _():
    s = served(lambda m, p, n: (200, {}, b"ok"))
    try:
        with Work() as w:
            w.put("j.plain", 'alert "%s/alert"\nshow 1\nshow 1 / 0\n' % s.url); r = subprocess.run([sys.executable, os.path.join(os.path.dirname(plain.__file__), "plain.py"), os.path.join(w.dir, "j.plain")], capture_output=True, text=True, timeout=30)
        body = json.loads(s.hits[0][3])["text"]; assert r.returncode == 1 and "line 3" in body and "divide by zero" in body
    finally: s.stop()
@ch(D, "--test mode sends nothing at all")
def _():
    s = served(lambda m, p, n: (200, {}, b"ok"))
    try:
        with Work() as w: w.run('send "x" to "%s/a"\npost("%s/b", 1)' % (s.url, s.url), _test=True)
        assert s.hits == []
    finally: s.stop()
@ch(D, "garbage from a server gives a plain message, never a crash")
def _():
    for body in (b"{not json", b"", b"\x00\xff\xfe", b"[1, 2"):
        s = served(lambda m, p, n: (200, {}, body))
        try:
            with Work() as w:
                for src in ('set r to fetch("%s/x")' % s.url, 'load t from "%s/x"' % s.url):
                    try: w.run(src)
                    except plain.PlainError: pass
        finally: s.stop()

# ================================================================ 9. language correctness
D = "9 Language core"
@ch(D, "order of operations: 2 + 3 * 4 - 6 / 2 = 11")
def _(): assert val("2 + 3 * 4 - 6 / 2") == 11 and val("(2 + 3) * (4 - 1)") == 15 and val("-2 + 5") == 3 and val("10 % 4 + 1") == 3
@ch(D, "0.1 + 0.2 = 0.3 and 1.1 * 3 = 3.3 are true")
def _(): assert val("0.1 + 0.2 = 0.3") is True and val("1.1 * 3 = 3.3") is True
@ch(D, "whole numbers never lose a digit (20-digit arithmetic)")
def _(): assert val("12345678901234567890 + 1") == 12345678901234567891 and val("99999999999 * 99999999999") == 9999999999800000000001
@ch(D, "scientific notation and leading-dot numbers")
def _(): assert val("1.5e3 + 2E-2 + .5") == 1500.52 and val("1e0 + 1") == 2
@ch(D, "factorial 20 and Fibonacci 30 by recursion are exact")
def _():
    with Work() as w:
        v = w.run("set a to f(20)\nset b to fib(30)\nto f(n)\n    if n <= 1\n        give 1\n    give n * f(n - 1)\nto fib(n)\n    if n < 2\n        give n\n    set x to 0\n    set y to 1\n    repeat n times\n        set t to x + y\n        set x to y\n        set y to t\n    give x"); assert v["a"] == 2432902008176640000 and v["b"] == 832040
@ch(D, "infinite recursion ends with a message, not a crash")
def _():
    with Work() as w:
        try: w.run("to f(n)\n    give f(n + 1)\nshow f(1)"); assert False
        except plain.PlainError as e: assert "never stops" in e.message
@ch(D, "list positions count from 1, and mistakes say so")
def _():
    assert val("a[1] + a[3]", a=[10, 20, 30]) == 40
    for src in ("show [1][0]", "show [1][2]"):
        try: val(src[5:]); assert False
        except plain.PlainError as e: assert "Counting starts at 1" in e.message
@ch(D, "a number or text is refused where true/false is needed")
def _():
    for src in ("if 5\n    show 1", 'if "a"\n    show 1'):
        try: plain.Interpreter(src, write=lambda x: None).run(); assert False
        except plain.PlainError as e: assert "true or false" in e.message
@ch(D, "quotes inside text, empty text and text joins")
def _(): assert val('"She said ""hi"""') == 'She said "hi"' and val('"" + "x"') == "x" and val('"a" + 1 + true') == "a1true"
@ch(D, "division by zero, unknown names and wrong argument counts all give plain messages")
def _():
    for src, key in (("1 / 0", "divide by zero"), ("nope + 1", "no value yet"), ("length(1, 2)", "needs 1 value"), ("sqrt(-1)", "cannot work"), ("1 +", "ends too early")):
        try: val(src); assert False, src
        except plain.PlainError as e: assert key in e.message, (src, e.message)

# ================================================================ run
if __name__ == "__main__":
    res, t0 = {}, time.time()
    for domain, name, fn in CH:
        try: fn(); ok, msg = True, ""
        except AssertionError as e: ok, msg = False, "wrong answer: %s" % e
        except Exception as e: ok, msg = False, "%s: %s" % (type(e).__name__, str(e)[:120])
        res.setdefault(domain, []).append((name, ok, msg))
        if not ok: print("FAIL [%s] %s -> %s" % (domain, name, msg))
    print("\n%-26s %s" % ("Domain", "passed"))
    tot = ok_ = 0
    for d, v in res.items(): p = sum(1 for x in v if x[1]); tot += len(v); ok_ += p; print("%-26s %d / %d" % (d, p, len(v)))
    print("%-26s %d / %d   (%.0f seconds)" % ("TOTAL", ok_, tot, time.time() - t0)); sys.exit(0 if ok_ == tot else 1)
