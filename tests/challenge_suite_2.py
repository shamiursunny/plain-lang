"""Round 2: 90 harder, adversarial problems (9 domains x 10). Run:  python tests/challenge_suite_2.py"""
import os, sys, math, json, time, subprocess, threading, http.server, datetime, random, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import stats
from sklearn import datasets, metrics
import challenge_suite as c1
from challenge_suite import val, Work, near, Srv, plain, rnd, rng
CH2 = []
def ch(domain, name):
    def deco(fn): CH2.append((domain, name, fn)); return fn
    return deco
def raises(src, key, **names):
    first = src.split(None, 1)[0] if src.strip() else ""
    prog = src if first in ("show", "set", "if", "to", "repeat", "seed", "save", "load") else "set r to " + src
    try:
        it = plain.Interpreter(prog, write=lambda x: None, retry_wait=0); it.globals.vars.update(names); it.run()
    except plain.PlainError as e: assert key in e.message, "message was: " + e.message; return
    raise AssertionError("no error for: " + src[:60])
PLAIN = os.path.join(os.path.dirname(os.path.abspath(plain.__file__)), "plain.py")
def cli(*a, cwd=None, **kw): return subprocess.run([sys.executable, PLAIN] + list(a), capture_output=True, text=True, cwd=cwd, timeout=120, **kw)

# ============================================================ 1. data cleaning
D = "1 Data cleaning"
@ch(D, "Windows line endings, BOM and trailing blank lines")
def _():
    with Work() as w:
        open(os.path.join(w.dir, "f.csv"), "wb").write(b"\xef\xbb\xbfa,b\r\n1,x\r\n2,y\r\n\r\n\r\n"); assert w.run('load t from "f.csv"')["t"] == [{"a": 1, "b": "x"}, {"a": 2, "b": "y"}]
@ch(D, "RFC 4180: quoted newlines, commas and doubled quotes")
def _():
    with Work() as w:
        w.put("f.csv", 'id,note\n1,"line1\nline2, with comma and ""quotes"""\n2,plain\n'); assert w.run('load t from "f.csv"')["t"][0]["note"] == 'line1\nline2, with comma and "quotes"'
@ch(D, "rows with too few or too many cells never crash or shift columns")
def _():
    with Work() as w:
        w.put("f.csv", "a,b,c\n1,2\n3,4,5,6\n"); assert w.run('load t from "f.csv"')["t"] == [{"a": 1, "b": 2, "c": ""}, {"a": 3, "b": 4, "c": 5}]
@ch(D, "header-only and empty files give empty tables that save and reload")
def _():
    with Work() as w:
        w.put("h.csv", "a,b\n"); w.put("e.csv", ""); v = w.run('load t from "h.csv"\nload u from "e.csv"\nsave t to "o.csv"\nload x from "o.csv"'); assert v["t"] == [] and v["u"] == [] and v["x"] == []
@ch(D, "blank and repeated headers get distinct usable names")
def _():
    with Work() as w:
        w.put("f.csv", ",a,a,\n1,2,3,4\n"); assert list(w.run('load t from "f.csv"')["t"][0]) == ["column", "a", "a_2", "column_2"]
@ch(D, "number(): +5, 1e3, 1.5E-3 read; 5% and 1,5 refused, never guessed")
def _():
    assert val("number(t)", t="+5") == 5 and val("number(t)", t="1e3") == 1000 and val("number(t)", t="1.5E-3") == 0.0015
    for bad in ("5%", "1,5", "12abc", "--5"): assert val("number(t, -1)", t=bad) == -1, bad
@ch(D, "two-digit years and day/month order that is only possible one way")
def _():
    for t, w in (("12/31/99", "1999-12-31"), ("03/04/24", "2024-03-04"), ("13/04/2024", "2024-04-13"), ("4/13/2024", "2024-04-13")): assert val("date(t)", t=t) == w, t
@ch(D, "trim collapses tabs, newlines and non-breaking spaces")
def _(): assert val("trim(t)", t="a\u00a0 b\n c\t d") == "a b c d"
@ch(D, "title() handles they're, O'Brien, don't, hyphens")
def _():
    for t, w in (("they're", "They're"), ("o'brien", "O'Brien"), ("DON'T", "Don't"), ("mary-jane smith", "Mary-Jane Smith"), ("ÉMILE zola", "Émile Zola")): assert val("title(t)", t=t) == w, (t, val("title(t)", t=t))
@ch(D, "digits() keeps only 0-9, not other scripts' digits")
def _(): assert val("digits(t)", t="\u0661\u0662\u0663 456 \u0967") == "456"

# ============================================================ 2. finance
D = "2 Finance and FP&A"
@ch(D, "IRR with two valid answers returns the lower one, and it is a true root")
def _():
    r = val("irr(a)", a=[-100, 230, -132]); near(r, 0.1, 1e-9); assert abs(-100 + 230 / (1 + r) - 132 / (1 + r) ** 2) < 1e-9
@ch(D, "IRR with no solution says so")
def _(): raises("show irr([100, 200])", "negative and one positive")
@ch(D, "NPV at 0% is the sum, at -50% works, at -100% is refused")
def _():
    assert val("npv(0, a)", a=[-10, 4, 7]) == 1; near(val("npv(-0.5, a)", a=[-10, 4, 7]), -10 + 8 + 28, 1e-12); raises("show npv(-1, [1, 2])", "above -1")
@ch(D, "XNPV with dates out of order equals the formula")
def _():
    d = ["2024-06-01", "2024-01-01", "2025-06-01"]; f = [-100, 40, 80]; base = datetime.date(2024, 6, 1)
    exp = sum(c / 1.1 ** ((datetime.date.fromisoformat(x) - base).days / 365) for c, x in zip(f, d)); near(val("xnpv(0.1, f, d)", f=f, d=d), exp, 1e-12)
@ch(D, "0% loan: equal payments, zero interest; fractional periods refused")
def _():
    s = val("amortize(1200, 0, 12)"); assert all(r["payment"] == 100 and r["interest"] == 0 for r in s) and s[-1]["balance"] == 0; raises("show amortize(1000, 0.01, 12.5)", "whole number")
@ch(D, "allocate: refunds, 50 billion, one weight; bad weights refused")
def _():
    for amt in (-100, -0.01, 5e10, 123456789.99, 0.01):
        for w in ([1, 1, 1], [3, 7], [1] * 7, [5]): parts = val("allocate(a, w, 2)", a=amt, w=w); assert sum(round(p * 100) for p in parts) == round(amt * 100), (amt, w)
    raises("show allocate(10, [0, 0])", "more than zero"); raises("show allocate(10, [1, -1])", "not negative")
@ch(D, "rounding like Excel: 2.675 -> 2.68, 1.005 -> 1.01, -2.5 -> -3, 0.5 -> 1")
def _():
    for x, p, w in ((2.675, 2, 2.68), (1.005, 2, 1.01), (-2.5, 0, -3), (2.5, 0, 3), (0.5, 0, 1), (-0.5, 0, -1), (1234.5678, 2, 1234.57), (-1.005, 2, -1.01)): assert val("round(%r, %d)" % (x, p)) == w, (x, p)
@ch(D, "CAGR of a decline: 200 to 100 in 5 years is -12.94%")
def _(): near(val("cagr(200, 100, 5)"), 0.5 ** 0.2 - 1, 1e-12)
@ch(D, "a million cent amounts add to exactly 10,000")
def _(): assert val("sum(a)", a=[0.01] * 1000000) == 10000 and val("sum(a)", a=[0.1] * 10) == 1 and val("average(a)", a=[0.1] * 10) == 0.1
@ch(D, "pmt at 0% and at an extreme rate")
def _(): assert val("pmt(0, 10, 1000)") == 100; near(val("pmt(5, 4, 1000)"), 1000 * 5 / (1 - 6 ** -4), 1e-12)

# ============================================================ 3. quant and risk
D = "3 Quant and risk"
@ch(D, "options at extremes: tiny time, tiny volatility, deep in/out of the money")
def _():
    c = val('bs("call", 100, 50, 0.000001, 0.05, 0.0001)'); assert abs(c["price"] - 50) < 1e-3 and all(math.isfinite(v) for v in c.values())
    p = val('bs("put", 100, 50, 0.5, 0.05, 0.2)'); assert p["price"] >= 0 and p["price"] < 1e-3
@ch(D, "implied vol refuses a price below intrinsic value")
def _(): raises('show implied_vol("call", 1, 100, 50, 1, 0.05)', "outside what the model allows")
@ch(D, "put-call parity for 10 years at 20% interest")
def _():
    c, p = val('bs("call", 80, 120, 10, 0.2, 0.35)'), val('bs("put", 80, 120, 10, 0.2, 0.35)'); near(c["price"] - p["price"], 80 - 120 * math.exp(-2), 1e-9)
@ch(D, "99.9% VaR on 1,000 returns equals the exact percentile")
def _():
    r = [float(v) for v in rng.normal(0, 0.02, 1000)]; near(val("var_hist(a, 0.999)", a=r), -float(np.percentile(r, 0.1)), 1e-12)
@ch(D, "drawdown: rising prices 0, falling to zero -100%")
def _(): assert val("max_drawdown(a)", a=[1, 2, 3, 4]) == 0 and val("max_drawdown(a)", a=[100, 50, 0]) == -1
@ch(D, "Sharpe: negative for losing strategy; constant returns refused")
def _(): assert val("sharpe(a, 0, 252)", a=[-0.01, -0.02, -0.015, 0.0]) < 0; raises("show sharpe([0.01, 0.01, 0.01])", "not all the same")
@ch(D, "constant series give a message, not NaN (correlation, beta)")
def _(): raises("show correlation([1, 1, 1], [1, 2, 3])", "not all the same"); raises("show beta([1, 2, 3], [5, 5, 5])", "not all the same")
@ch(D, "log returns of zero or negative prices are blank, not errors or NaN")
def _(): assert val("log_returns(a)", a=[100, 0, 50, -5, 20]) == ["", "", "", "", ""]
@ch(D, "normal(): zero spread is exact; same seed same draws, different seed different")
def _():
    assert val("normal(5, 0)") == 5
    with Work() as w:
        a = w.run("seed(1)\nset x to normal(0, 1)\nset y to normal(0, 1)"); b = w.run("seed(1)\nset x to normal(0, 1)\nset y to normal(0, 1)"); c = w.run("seed(2)\nset x to normal(0, 1)")
        assert (a["x"], a["y"]) == (b["x"], b["y"]) and a["x"] != c["x"]
@ch(D, "Greeks keep their signs and bounds across 300 random options")
def _():
    for _ in range(300):
        S, K, T, r, s = rnd.uniform(20, 200), rnd.uniform(20, 200), rnd.uniform(0.05, 3), rnd.uniform(0, 0.08), rnd.uniform(0.05, 0.9)
        c, p = val('bs("call", %r, %r, %r, %r, %r)' % (S, K, T, r, s)), val('bs("put", %r, %r, %r, %r, %r)' % (S, K, T, r, s))
        assert 0 <= c["delta"] <= 1 and -1 <= p["delta"] <= 0 and c["gamma"] >= 0 and c["vega"] >= 0 and abs(c["gamma"] - p["gamma"]) < 1e-12 and abs(c["vega"] - p["vega"]) < 1e-9

# ============================================================ 4. statistics
D = "4 Statistics"
@ch(D, "Welch t-test with a tiny p-value (about 1e-40) keeps 6 digits")
def _():
    a, b = [float(v) for v in rng.normal(100, 1, 200)], [float(v) for v in rng.normal(103, 1.5, 150)]; w = stats.ttest_ind(a, b, equal_var=False); r = val("ttest(a, b)", a=a, b=b)
    assert w.pvalue < 1e-30 and abs(r["p"] - w.pvalue) / w.pvalue < 1e-6
@ch(D, "percentile edges: 0, 100, one value, two values")
def _(): assert val("percentile(a, 0)", a=[3, 1, 2]) == 1 and val("percentile(a, 100)", a=[3, 1, 2]) == 3 and val("percentile(a, 37)", a=[9]) == 9 and val("percentile(a, 50)", a=[2, 4]) == 3
@ch(D, "chi-square on a 3x4 table matches scipy")
def _():
    a = list(rng.choice(["a", "b", "c"], 500)); b = [rnd.choice("wxyz") if rnd.random() < 0.6 else ("w" if x == "a" else "z") for x in a]
    import pandas as pd
    c2 = stats.chi2_contingency(pd.crosstab(pd.Series(a), pd.Series(b)), correction=False); r = val("chi_square(a, b)", a=a, b=b); near(r["chi2"], c2[0], 1e-9); near(r["p"], c2[1], 1e-6); assert r["df"] == c2[2]
@ch(D, "99.9% confidence interval on 3 values (heavy tails) matches scipy")
def _():
    x = [4.1, 5.7, 3.3]; lo, hi = stats.t.interval(0.999, 2, loc=np.mean(x), scale=stats.sem(x)); r = val("ci_mean(a, 0.999)", a=x); near(r["low"], float(lo), 1e-8); near(r["high"], float(hi), 1e-8)
@ch(D, "skew and kurtosis on the smallest allowed samples; constant data refused")
def _():
    near(val("skewness(a)", a=[1, 2, 7]), float(stats.skew([1, 2, 7], bias=False)), 1e-10); near(val("kurtosis(a)", a=[1, 2, 7, 20]), float(stats.kurtosis([1, 2, 7, 20], bias=False)), 1e-10); raises("show skewness([4, 4, 4])", "not all the same")
@ch(D, "regression stays exact with values near a billion")
def _():
    x = [1e9 + t for t in range(10)]; g = val("regress(x, y)", x=x, y=[2 * v + 1 for v in x]); near(g["slope"], 2, 1e-9); near(g["intercept"], 1, 1e-6); near(g["r2"], 1, 1e-12)
@ch(D, "median with duplicates, even and odd counts, blanks")
def _(): assert val("median(a)", a=[5, 5, 5, 1]) == 5 and val("median(a)", a=[1, 2, 3, 4]) == 2.5 and val("median(a)", a=["", 9, "", 1, 5]) == 5
@ch(D, "100,000-point correlation is exactly 1 for y = x + constant, and fast")
def _():
    x = [float(v) for v in rng.normal(0, 1, 100000)]; t = time.time(); r = val("correlation(a, b)", a=x, b=[v + 7 for v in x]); assert abs(r - 1) < 1e-12 and time.time() - t < 3
@ch(D, "A/B test with zero conversions in one arm; all-success refused")
def _():
    r = val("ab_test(0, 1000, 5, 1000)"); pp = 5 / 2000; z = 0.005 / math.sqrt(pp * (1 - pp) * 2 / 1000); near(r["z"], z, 1e-9); near(r["p"], 2 * float(stats.norm.sf(z)), 1e-6); assert r["lift"] == ""; raises("show ab_test(10, 10, 10, 10)", "all successes")
@ch(D, "constant data in histogram and a single-row describe do not crash")
def _():
    assert [x["count"] for x in val("histogram(a, 3)", a=[5, 5, 5, 5])] == [4, 0, 0]; d = val("describe(t)", t=[{"a": 5}]); assert d[0]["stdev"] == "" and d[0]["mean"] == 5

# ============================================================ 5. forecasting and time
D = "5 Forecasting and time"
@ch(D, "trend with 2 points is exact; 1 point refused")
def _(): assert val("trend(a, 2)", a=[10, 20]) == [30, 40]; raises("show trend([5], 1)", "at least 2")
@ch(D, "seasonal needs two full seasons: 2p works, 2p-1 refused")
def _():
    assert len(val("seasonal(a, 4, 3)", a=[10, 12, 14, 11, 20, 24, 28, 22])) == 3; raises("show seasonal([1, 2, 3, 4, 5, 6, 7], 4, 1)", "two full seasons")
@ch(D, "seasonal on noiseless monthly data is within 5% for a full year")
def _():
    s = [0.8, 0.85, 0.95, 1, 1.05, 1.1, 1.0, 0.95, 1.05, 1.15, 1.25, 1.4]; f = lambda t: (1000 + 20 * t) * s[(t - 1) % 12]; got = val("seasonal(a, 12, 12)", a=[f(t) for t in range(1, 37)])
    assert max(abs(g - f(t)) / f(t) for g, t in zip(got, range(37, 49))) < 0.05
@ch(D, "rolling_std window equal to the data, and bigger than the data")
def _():
    x = [1.0, 2.0, 4.0, 8.0]; r = val("rolling_std(a, 4)", a=x); assert r[:3] == ["", "", ""] and abs(r[3] - float(np.std(x, ddof=1))) < 1e-12; assert val("rolling_avg(a, 9)", a=x) == [""] * 4
@ch(D, "ema with span 1 is the series itself")
def _(): assert val("ema(a, 1)", a=[3, 1, 4, 1, 5]) == [3, 1, 4, 1, 5]
@ch(D, "percent change after a zero is blank; after a negative is computed")
def _(): assert val("pct_change(a)", a=[0, 5, 10]) == ["", "", 1] and val("pct_change(a)", a=[-10, -5]) == ["", -0.5]
@ch(D, "add_months across leap days and negatives")
def _():
    for d, n, w in (("2024-02-29", 12, "2025-02-28"), ("2024-02-29", 48, "2028-02-29"), ("2024-02-29", -24, "2022-02-28"), ("2024-03-31", -1, "2024-02-29"), ("2023-12-31", 2, "2024-02-29")): assert val("add_months(d, n)", d=d, n=n) == w, (d, n)
@ch(D, "days between: negative, zero, over a century")
def _(): assert val('days_between("2024-03-01", "2024-02-01")') == -29 and val('days_between("2024-05-05", "2024-05-05")') == 0 and val('days_between("1900-01-01", "2000-01-01")') == 36524
@ch(D, "the same day written five ways gives the same period")
def _(): assert {val('period(d, "month")', d=d) for d in ("2024-05-17", "05/17/2024", "17 May 2024", "May 17, 2024", "20240517")} == {"2024-05"}
@ch(D, "compound with -50% halves each period; -100% refused")
def _(): assert val("compound(100, -0.5, 3)") == [50, 25, 12.5]; raises("show compound(100, -1, 3)", "above -1")

# ============================================================ 6. data engineering
D = "6 Data engineering"
@ch(D, "300,000 rows: group and join are exact and finish in under 25 seconds")
def _():
    n = 300000; rows = [dict(k=i % 1000, v=i % 97) for i in range(n)]; dim = [dict(k=k, name="n%d" % k) for k in range(1000)]; t = time.time()
    with Work() as w: v = w.run("join rows with dim by k\ngroup rows by k into g", rows=rows, dim=dim)
    assert sum(r["v"] for r in v["g"]) == sum(r["v"] for r in rows) and len(v["rows"]) == n and all(r["name"] == "n%d" % r["k"] for r in v["rows"][:5000]) and time.time() - t < 25
@ch(D, "join with repeated keys on the right: first match, no extra rows")
def _():
    with Work() as w: v = w.run("join a with b by k", a=[dict(k=1, x="a"), dict(k=2, x="b")], b=[dict(k=1, y="first"), dict(k=1, y="second")]); assert v["a"] == [{"k": 1, "x": "a", "y": "first"}, {"k": 2, "x": "b", "y": ""}]
@ch(D, "unique over several columns with blanks")
def _():
    rows = [dict(a="", b=""), dict(a="", b=""), dict(a="x", b=""), dict(a="x", b=""), dict(a="", b="y"), dict(a="", b="y")]
    with Work() as w: v = w.run("unique t by a, b", t=rows); assert len(v["t"]) == 2 + 1 + 1 and len(v["removed"]) == 2
@ch(D, "sorting is stable: ties keep their original order")
def _():
    rows = [dict(k=i % 5, i=i) for i in range(1000)]
    with Work() as w: v = w.run("sort t by k", t=rows); got = [r["i"] for r in v["t"]]; assert got == sorted(range(1000), key=lambda i: i % 5)
@ch(D, "SQLite column mixing numbers and text: no crash, no value changed")
def _():
    rows = [dict(v=5), dict(v="five"), dict(v=7.5), dict(v="")]
    with Work() as w: back = w.run('save t to "m.db#t"\nload u from "m.db#t"', t=rows)["u"]
    assert [str(r["v"]) for r in back] == ["5", "five", "7.5", ""]
@ch(D, "Excel limits are reported, never silently truncated (cell length, column count)")
def _():
    with Work() as w:
        for rows, key in (([dict(a="x" * 40000)], "32,767"), ([{"c%d" % i: 1 for i in range(17000)}], "16,384")):
            try: w.run('save t to "o.xlsx"', t=rows); assert False
            except plain.PlainError as e: assert key in e.message, e.message
        assert not os.path.exists(os.path.join(w.dir, "o.xlsx"))
        assert w.run('save t to "o.csv"\nload u from "o.csv"', t=[dict(a="x" * 40000)])["u"][0]["a"] == "x" * 40000
@ch(D, "JSON nested 5,000 levels deep gives a message, not a crash")
def _():
    with Work() as w:
        w.put("d.json", '{"a":' * 5000 + "1" + "}" * 5000)
        try: w.run('load t from "d.json"')
        except plain.PlainError: pass
@ch(D, "six jobs started at once: one runs, the others are told to wait")
def _():
    with Work() as w:
        w.put("j.plain", "set x to 0\nrepeat 700000 times\n    set x to x + 1\n"); ps = [subprocess.Popen([sys.executable, PLAIN, os.path.join(w.dir, "j.plain")], stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(6)]
        codes = [p.wait(timeout=120) for p in ps]; assert set(codes) <= {0, 3} and 0 in codes and 3 in codes, codes; assert not os.path.exists(os.path.join(w.dir, "j.lock"))
@ch(D, "saving onto a folder name is a clear error and leaves nothing behind")
def _():
    with Work() as w:
        os.mkdir(os.path.join(w.dir, "adir")); 
        try: w.run('save t to "adir"', t=[dict(a=1)]); assert False
        except plain.PlainError as e: assert "cannot write" in e.message
        assert not [f for f in os.listdir(w.dir) if f.endswith(".tmp")]
@ch(D, "a 1 MB text cell survives CSV, JSON, JSON lines and SQLite exactly")
def _():
    big = "line\n" + "\u00e9\u4e2d, \"q\" " * 60000; rows = [dict(id=1, t=big)]
    with Work() as w:
        for ext in ("csv", "json", "jsonl", "db#t"): assert w.run('save t to "f.%s"\nload u from "f.%s"' % (ext, ext), t=rows)["u"] == rows, ext

# ============================================================ 7. machine learning
D = "7 Machine learning"
def blobs(n, k, std, seed):
    X, y = datasets.make_blobs(n_samples=n, centers=k, cluster_std=std, random_state=seed); return [dict(x1=float(a), x2=float(b), y=int(c)) for (a, b), c in zip(X, y)]
@ch(D, "5 classes: tree, forest and k-nearest all above 97%; confusion counts add to n")
def _():
    t = blobs(600, 5, 0.9, 4); p = val("split_data(t, 0.3, 1)", t=t); te = p["test"]
    for fit in ('fit_tree(t, "y", ["x1","x2"], 6)', 'fit_forest(t, "y", ["x1","x2"], 30, 1)', 'fit_knn(t, "y", ["x1","x2"], 5)'):
        m = val(fit, t=p["train"]); g = val("predict(m, t)", m=m, t=te); assert val("accuracy(a, g)", a=[r["y"] for r in te], g=g) > 0.97
    assert sum(r["count"] for r in val("confusion(a, g)", a=[r["y"] for r in te], g=g)) == len(te)
@ch(D, "1% positives: the baseline has 99% accuracy and F1 of 0 (so accuracy alone must not be trusted)")
def _():
    t = [dict(a=float(rng.normal()), b=float(rng.normal()), y="yes" if i % 100 == 0 else "no") for i in range(1000)]; b = val('compare_models(t, "y", ["a","b"], 1)', t=t); base = [r for r in b if r["model"].startswith("baseline")][0]
    assert base["accuracy"] >= 0.98 and base["f1"] == 0
@ch(D, "perfectly repeated columns are refused with advice")
def _():
    t = [dict(a=float(i), b=2.0 * i, y=float(3 * i)) for i in range(20)]; raises('show fit_linear(t, "y", ["a", "b"])', "cannot be solved", t=t)
@ch(D, "separable classes: refused with advice, then solved with a penalty")
def _():
    t = [dict(x=float(i), y=0 if i < 10 else 1) for i in range(20)]; raises('show fit_logistic(t, "y", ["x"])', "perfectly separated", t=t)
    m = val('fit_logistic(t, "y", ["x"], 0.1)', t=t); assert val("accuracy(y of t, predict(m, t))", m=m, t=t) == 1
@ch(D, "constant features and fewer distinct points than groups do not crash")
def _():
    t = [dict(a=5.0, b=float(i % 2), y=i % 2) for i in range(30)]; m = val('fit_knn(t, "y", ["a","b"], 3)', t=t); assert val("accuracy(y of t, predict(m, t))", m=m, t=t) == 1
    km = val('kmeans(t, ["a","b"], 3, 1)', t=t); assert sum(km["sizes"]) == 30
@ch(D, "a target with one value: a tree predicts it, logistic refuses")
def _():
    t = [dict(a=float(i), y="same") for i in range(10)]; assert set(val('predict(fit_tree(t, "y", ["a"], 3), t)', t=t)) == {"same"}; raises('show fit_logistic(t, "y", ["a"])', "exactly two", t=t)
@ch(D, "R-squared against constant actuals is refused; perfect guesses give RMSE 0")
def _(): raises("show r2_score([5, 5, 5], [4, 5, 6])", "not all the same"); assert val("rmse(a, a)", a=[1, 2, 3]) == 0
@ch(D, "predicting with a missing or blank column names the column")
def _():
    t = [dict(a=float(i), b=float(i % 3), y=float(i)) for i in range(10)]; m = val('fit_linear(t, "y", ["a", "b"])', t=t)
    raises("show predict(m, [r])", 'no column called "b"', m=m, r=dict(a=1.0)); raises("show predict(m, [r])", "blank", m=m, r=dict(a=1.0, b=""))
@ch(D, "split_data with duplicate rows: sizes add up, same seed same split")
def _():
    t = [dict(a=i % 5, b=i % 3) for i in range(100)]; p = val("split_data(t, 0.3, 8)", t=t); q = val("split_data(t, 0.3, 8)", t=t); assert len(p["train"]) + len(p["test"]) == 100 and p == q
@ch(D, "leave-one-out cross-validation works, too many folds refused, results repeat")
def _():
    t = [dict(a=float(i), y="hi" if i > 10 else "lo") for i in range(24)]; r = val('cross_validate(t, "y", ["a"], "tree", 24, 3)', t=t); assert r["folds"] == 24 and r["score"] > 0.9
    assert r == val('cross_validate(t, "y", ["a"], "tree", 24, 3)', t=t); raises('show cross_validate(t, "y", ["a"], "tree", 25)', "between 2 and 24", t=t)

# ============================================================ 8. APIs and reliability
D = "8 APIs and reliability"
class Raw:
    """A server that can misbehave: send less than it promised, close at once, or loop redirects."""
    def __init__(self, mode):
        outer = self; self.hits = 0
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                outer.hits += 1
                if mode == "short": self.send_response(200); self.send_header("Content-Length", "1000"); self.end_headers(); self.wfile.write(b"abc"); self.wfile.flush(); self.close_connection = True
                elif mode == "loop": self.send_response(302); self.send_header("Location", "/again"); self.end_headers()
                elif mode == "empty": self.send_response(204); self.end_headers()
                elif mode == "nan": b = b'{"v": [1, NaN, 3]}'; self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
                elif mode == "bom": b = b'\xef\xbb\xbf{"id": 12345678901234567890}'; self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
                elif mode == "latin": b = '{"name": "Jos\xe9"}'.encode("latin-1"); self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
                else: self.send_response(500); self.end_headers()
            def do_POST(self): self.do_GET()
        self.h = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); self.url = "http://127.0.0.1:%d" % self.h.server_address[1]; threading.Thread(target=self.h.serve_forever, daemon=True).start()
    def stop(self): self.h.shutdown(); self.h.server_close()
def raw(mode, fn):
    s = Raw(mode)
    try: return fn(s)
    finally: s.stop()
@ch(D, "a server that hangs up mid-answer gives a plain message, never a traceback")
def _():
    def go(s):
        with Work() as w:
            try: w.run('set r to fetch("%s/x")' % s.url); assert False
            except plain.PlainError: pass
    raw("short", go)
@ch(D, "429 Too Many Requests is retried and then succeeds")
def _():
    s = c1.served(lambda m, p, n: (429, {}, b"") if n < 3 else (200, {}, b'{"ok": 1}'))
    try:
        with Work() as w: assert w.run('set r to fetch("%s/x")' % s.url)["r"] == {"ok": 1}
    finally: s.stop()
@ch(D, "a redirect loop ends with a message")
def _():
    def go(s):
        with Work() as w:
            try: w.run('set r to fetch("%s/x")' % s.url); assert False
            except plain.PlainError: pass
    raw("loop", go)
@ch(D, "NaN inside JSON becomes a blank, so it cannot poison a total")
def _():
    def go(s):
        with Work() as w: assert w.run('set r to fetch("%s/x")\nset t to sum(v of r)' % s.url)["t"] == 4
    raw("nan", go)
@ch(D, "a password inside the address is never shown in the error")
def _():
    with Work() as w:
        try: w.run('load t from "http://admin:hunter2@127.0.0.1:1/x"'); assert False
        except plain.PlainError as e: assert "hunter2" not in e.message
@ch(D, "a reply in Latin-1 is read without a crash")
def _():
    def go(s):
        with Work() as w: r = w.run('set r to fetch("%s/x")' % s.url)["r"]; assert isinstance(r, (dict, str))
    raw("latin", go)
@ch(D, "a reply with a byte-order mark and a 20-digit number stays exact")
def _():
    def go(s):
        with Work() as w: assert w.run('set r to fetch("%s/x")' % s.url)["r"] == {"id": 12345678901234567890}
    raw("bom", go)
@ch(D, "emoji and accents arrive exactly in a posted message")
def _():
    s = c1.served(lambda m, p, n: (200, {}, b"{}"))
    try:
        with Work() as w: w.run('send "caf\u00e9 \U0001F600 \u4e2d\u6587" to "%s/h"' % s.url)
        assert json.loads(s.hits[0][3])["text"] == "caf\u00e9 \U0001F600 \u4e2d\u6587"
    finally: s.stop()
@ch(D, "the alert address being down does not hide the real error")
def _():
    def go(s):
        with Work() as w:
            w.put("j.plain", 'alert "%s/a"\nshow 1 / 0\n' % s.url); r = cli(os.path.join(w.dir, "j.plain")); assert r.returncode == 1 and "divide by zero" in r.stderr and "Traceback" not in r.stderr
    raw("500", go)
@ch(D, "an empty reply (204) is an empty value, not a crash")
def _():
    def go(s):
        with Work() as w: assert w.run('set r to fetch("%s/x")' % s.url)["r"] == ""
    raw("empty", go)

# ============================================================ 9. language core
D = "9 Language core"
@ch(D, "recursion: depth 250 works, depth 400 stops with a message")
def _():
    with Work() as w:
        assert w.run("set r to f(250)\nto f(n)\n    if n <= 1\n        give 1\n    give n + f(n - 1)")["r"] == 250 * 251 // 2
        raises("show f(400)\nto f(n)\n    if n <= 1\n        give 1\n    give n + f(n - 1)", "never stops")
@ch(D, "a 5,000-line program loads and runs in under 5 seconds")
def _():
    src = "\n".join("set v%d to %d + 1" % (i, i) for i in range(5000)) + "\nshow v4999"; out = []; t = time.time(); plain.Interpreter(src, write=out.append).run(); assert out == ["5000"] and time.time() - t < 5
@ch(D, "# inside text and a comment after text")
def _(): out = []; plain.Interpreter('show "a # b" # comment\nshow "#"', write=out.append).run(); assert out == ["a # b", "#"]
@ch(D, "accented names give a message, not a crash")
def _(): raises("set caf\u00e9 to 1", "do not understand")
@ch(D, "tab indentation works; a bad dedent is explained")
def _():
    out = []; plain.Interpreter("if true\n\tshow 1\n\tif true\n\t\tshow 2", write=out.append).run(); assert out == ["1", "2"]; raises("if true\n        show 1\n    show 2", "indented too far")
@ch(D, "numbers too big for a float: a message, not inf or a crash")
def _(): raises("show 1e308 * 10", "too large"); raises("set x to 1\nrepeat 400 times\n    set x to x * 10\nshow x / 3", "too large")
@ch(D, "booleans and numbers are never silently equal")
def _(): assert val("true = 1") is False and val("false = 0") is False; raises("show 1 < true", "compare")
@ch(D, "a variable may share a name with a function")
def _(): assert val('(length) + length("ab")' if False else 'length("ab")') == 2; out = []; plain.Interpreter('set length to 5\nshow length + 1, length("ab")', write=out.append).run(); assert out == ["6 2"]
@ch(D, "changing a list inside a loop over it terminates")
def _(): out = []; plain.Interpreter("set l to [1, 2, 3]\nrepeat each x in l\n    add x * 10 to l\nshow length(l)", write=out.append).run(); assert out == ["6"]
@ch(D, "20 nested function calls and a loop of 100,000 steps stay exact")
def _():
    out = []; plain.Interpreter("to a(n)\n    give n + 1\nto b(n)\n    give a(a(n))\nset t to 0\nrepeat 100000 times\n    set t to t + b(1)\nshow t", write=out.append).run(); assert out == ["300000"]

# ============================================================ run
if __name__ == "__main__":
    res, t0 = {}, time.time()
    for domain, name, fn in CH2:
        try: fn(); ok, msg = True, ""
        except AssertionError as e: ok, msg = False, "wrong: %s" % (str(e)[:150] or "assertion")
        except Exception as e: ok, msg = False, "%s: %s" % (type(e).__name__, str(e)[:150])
        res.setdefault(domain, []).append((name, ok, msg))
        if not ok: print("FAIL [%s] %s\n      %s" % (domain, name, msg))
    print("\n%-26s passed" % "Round 2 domain"); tot = okc = 0
    for d, v in res.items(): p = sum(1 for x in v if x[1]); tot += len(v); okc += p; print("%-26s %d / %d" % (d, p, len(v)))
    print("%-26s %d / %d   (%.0f s)" % ("TOTAL", okc, tot, time.time() - t0)); sys.exit(0 if okc == tot else 1)
