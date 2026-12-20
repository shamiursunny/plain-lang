"""Accuracy audit for Plain. Compares Plain with numpy, scipy, pandas and scikit-learn on random data, real datasets
and file round trips. Needs: pip install numpy scipy pandas scikit-learn openpyxl
Run from the project folder:  python tests/accuracy_audit.py"""
import os, sys, math, random, tempfile, shutil, warnings, time, datetime
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats, optimize
from sklearn import datasets, linear_model, tree, ensemble, neighbors, cluster, preprocessing, metrics, model_selection
import plain

R = {}          # category -> list of (name, error or None, ok)
def rec(cat, name, ok, err=0.0):
    R.setdefault(cat, []).append((name, ok, err))
    if not ok: print("  FAIL [%s] %s (error %.3g)" % (cat, name, err))
def close(cat, name, got, want, tol=1e-8, atol=1e-10):
    """Passes when the difference is within tol of the answer, or within atol (floating point noise near zero)."""
    diff = abs(got - want)
    rec(cat, name, diff <= atol + tol * abs(want), diff / max(abs(want), 1e-9) if diff > atol else 0.0)
def val(expr, **names):
    it = plain.Interpreter("set r to " + expr, write=lambda x: None)
    it.globals.vars.update(names); it.run(); return it.globals.vars["r"]
def run_src(src, base=None, **names):
    out = []
    it = plain.Interpreter(src, write=out.append, base_dir=base or ".", logger=lambda m: None)
    it.globals.vars.update(names); it.run(); return it
rng = np.random.default_rng(2026)

# ---------------------------------------------------------------- 1. statistics on random data
cat = "Statistics (random data)"
for trial in range(150):
    n = int(rng.integers(8, 400))
    kind = trial % 4
    x = [rng.normal(50, 12, n), rng.exponential(3, n), rng.standard_t(3, n) * 5, rng.integers(0, 40, n).astype(float)][kind]
    y = 0.4 * x + rng.normal(0, 4, n)
    xl, yl = [float(v) for v in x], [float(v) for v in y]
    close(cat, "median", val("median(a)", a=xl), float(np.median(x)), 1e-10)
    close(cat, "variance", val("variance(a)", a=xl), float(np.var(x, ddof=1)), 1e-9)
    close(cat, "stdev", val("stdev(a)", a=xl), float(np.std(x, ddof=1)), 1e-9)
    p = float(rng.uniform(0, 100)); close(cat, "percentile", val("percentile(a, %r)" % p, a=xl), float(np.percentile(x, p)), 1e-9)
    close(cat, "correlation", val("correlation(a, b)", a=xl, b=yl), float(np.corrcoef(x, y)[0, 1]), 1e-9)
    close(cat, "covariance", val("covariance(a, b)", a=xl, b=yl), float(np.cov(x, y)[0, 1]), 1e-9)
    if np.std(x) > 0:
        close(cat, "skewness", val("skewness(a)", a=xl), float(stats.skew(x, bias=False)), 1e-8)
        close(cat, "kurtosis", val("kurtosis(a)", a=xl), float(stats.kurtosis(x, bias=False)), 1e-8)
        lr = stats.linregress(x, y); g = val("regress(a, b)", a=xl, b=yl)
        close(cat, "regress slope", g["slope"], lr.slope, 1e-8); close(cat, "regress intercept", g["intercept"], lr.intercept, 1e-8)
        close(cat, "regress r2", g["r2"], lr.rvalue ** 2, 1e-8)
    m = int(rng.integers(8, 200)); z = rng.normal(52, 15, m); zl = [float(v) for v in z]
    w = stats.ttest_ind(x, z, equal_var=False); t = val("ttest(a, b)", a=xl, b=zl)
    close(cat, "ttest t", t["t"], float(w.statistic), 1e-8); close(cat, "ttest p", t["p"], float(w.pvalue), 1e-7, 1e-15); close(cat, "ttest df", t["df"], float(w.df), 1e-8)
    lvl = float(rng.choice([0.8, 0.9, 0.95, 0.99])); lo, hi = stats.t.interval(lvl, n - 1, loc=np.mean(x), scale=stats.sem(x)); ci = val("ci_mean(a, %r)" % lvl, a=xl)
    close(cat, "ci low", ci["low"], float(lo), 1e-8); close(cat, "ci high", ci["high"], float(hi), 1e-8)
    a_ = list(rng.choice(["a", "b", "c"], 120)); b_ = list(rng.choice(["u", "v", "w"], 120)); ct = pd.crosstab(pd.Series(a_), pd.Series(b_)); c2 = stats.chi2_contingency(ct, correction=False)
    if ct.shape == (3, 3):
        ch = val("chi_square(a, b)", a=a_, b=b_); close(cat, "chi2", ch["chi2"], float(c2[0]), 1e-9); close(cat, "chi2 p", ch["p"], float(c2[1]), 1e-6, 1e-15)
    s1, s2 = int(rng.integers(1, 400)), int(rng.integers(1, 400)); n1, n2 = s1 + int(rng.integers(5, 600)), s2 + int(rng.integers(5, 600))
    ab = val("ab_test(%d, %d, %d, %d)" % (s1, n1, s2, n2)); pp = (s1 + s2) / (n1 + n2); zz = (s2 / n2 - s1 / n1) / math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    close(cat, "ab z", ab["z"], zz, 1e-9); close(cat, "ab p", ab["p"], 2 * float(stats.norm.sf(abs(zz))), 1e-7, 1e-15)

# ---------------------------------------------------------------- 2. time series vs pandas
cat = "Time series (vs pandas)"
def lists_close(name, got, want, tol=1e-9):
    ok = len(got) == len(want); worst = 0.0
    for g, w in zip(got, want):
        if w != w:
            ok &= (g == "")
        elif g == "":
            ok = False
        else:
            d = abs(g - w); e = d / max(abs(w), 1e-9) if d > 1e-12 else 0.0; worst = max(worst, e); ok &= d <= 1e-12 + tol * abs(w)
    rec(cat, name, ok, worst)
for trial in range(40):
    n = int(rng.integers(30, 300)); px = list(100 * np.cumprod(1 + rng.normal(0.0005, 0.02, n))); s = pd.Series(px); k = int(rng.integers(2, 20))
    lists_close("pct_change", val("pct_change(a)", a=px), list(s.pct_change())); lists_close("diff", val("diff(a)", a=px), list(s.diff()))
    lists_close("log_returns", val("log_returns(a)", a=px), list(np.log(s).diff())); lists_close("cumsum", val("cumsum(a)", a=px), list(s.cumsum()))
    lists_close("rolling_avg", val("rolling_avg(a, %d)" % k, a=px), list(s.rolling(k).mean())); lists_close("rolling_sum", val("rolling_sum(a, %d)" % k, a=px), list(s.rolling(k).sum()))
    lists_close("rolling_std", val("rolling_std(a, %d)" % k, a=px), list(s.rolling(k).std()), tol=2e-6); lists_close("ema", val("ema(a, %d)" % k, a=px), list(s.ewm(span=k, adjust=False).mean()))
    lists_close("lag", val("lag(a, %d)" % k, a=px), list(s.shift(k))); lists_close("drawdown", val("drawdown(a)", a=px), list(s / s.cummax() - 1))
    r = list(s.pct_change().dropna()); ppy = int(rng.choice([12, 52, 252]))
    close(cat, "volatility", val("volatility(a, %d)" % ppy, a=r), float(np.std(r, ddof=1) * math.sqrt(ppy)), 1e-9)
    close(cat, "sharpe", val("sharpe(a, 0.0001, %d)" % ppy, a=r), float((np.mean(r) - 0.0001) / np.std(r, ddof=1) * math.sqrt(ppy)), 1e-9)
    close(cat, "max_drawdown", val("max_drawdown(a)", a=px), float((s / s.cummax() - 1).min()), 1e-9)
    q = np.percentile(r, 5); close(cat, "var_hist", val("var_hist(a, 0.95)", a=r), float(-q), 1e-9)
    close(cat, "es_hist", val("es_hist(a, 0.95)", a=r), float(-np.mean([v for v in r if v <= q])), 1e-9)

# ---------------------------------------------------------------- 3. finance
cat = "Finance and options"
def npv_np(rate, cf): return sum(c / (1 + rate) ** t for t, c in enumerate(cf))
for trial in range(120):
    n = int(rng.integers(3, 12)); cf = [-float(rng.integers(500, 5000))] + [float(rng.integers(50, 1500)) for _ in range(n)]
    r = float(rng.uniform(-0.05, 0.4))
    close(cat, "npv", val("npv(%r, a)" % r, a=cf), npv_np(r, cf), 1e-10)
    if sum(cf[1:]) > -cf[0]:                      # one sign change, so exactly one rate works
        want = optimize.brentq(lambda x: npv_np(x, cf), -0.9, 50); got = val("irr(a)", a=cf)
        close(cat, "irr", got, want, 1e-9); rec(cat, "irr makes npv zero", abs(npv_np(got, cf)) < 1e-6, abs(npv_np(got, cf)))
    pr, rt, per = float(rng.integers(1000, 900000)), float(rng.uniform(0.001, 0.02)), int(rng.integers(6, 360))
    close(cat, "pmt", val("pmt(%r, %d, %r)" % (rt, per, pr)), pr * rt / (1 - (1 + rt) ** -per), 1e-10)
    sched = val("amortize(%r, %r, %d)" % (pr, rt, per)); rec(cat, "amortize ends at zero", abs(sched[-1]["balance"]) < 1e-6, abs(sched[-1]["balance"]))
    close(cat, "amortize principal repaid", sum(x["principal"] for x in sched), pr, 1e-9)
    close(cat, "fv/pv roundtrip", val("pv(fv(%r, %r, %d), %r, %d)" % (pr, rt, per, rt, per)), pr, 1e-10)
    close(cat, "cagr", val("cagr(%r, %r, 7)" % (pr, pr * 2.5)), (2.5) ** (1 / 7) - 1, 1e-10)
    d0 = datetime.date(2020, 1, 1); days = sorted(int(v) for v in rng.integers(30, 2000, len(cf) - 1)); ds = [d0.isoformat()] + [(d0 + datetime.timedelta(days=v)).isoformat() for v in days]
    xn = lambda x: sum(c / (1 + x) ** ((datetime.date.fromisoformat(d) - d0).days / 365.0) for c, d in zip(cf, ds))
    close(cat, "xnpv", val("xnpv(%r, a, d)" % r, a=cf, d=ds), xn(r), 1e-10)
    if sum(cf[1:]) > -cf[0] and xn(-0.9) * xn(100) < 0: close(cat, "xirr", val("xirr(a, d)", a=cf, d=ds), optimize.brentq(xn, -0.9, 100), 1e-8)
    S, K, T, rr, sg = float(rng.uniform(20, 200)), float(rng.uniform(20, 200)), float(rng.uniform(0.05, 3)), float(rng.uniform(0, 0.08)), float(rng.uniform(0.05, 0.8))
    d1 = (math.log(S / K) + (rr + sg * sg / 2) * T) / (sg * math.sqrt(T)); d2 = d1 - sg * math.sqrt(T); N = stats.norm
    c = S * N.cdf(d1) - K * math.exp(-rr * T) * N.cdf(d2); p = K * math.exp(-rr * T) * N.cdf(-d2) - S * N.cdf(-d1)
    bc = val('bs("call", %r, %r, %r, %r, %r)' % (S, K, T, rr, sg)); bp = val('bs("put", %r, %r, %r, %r, %r)' % (S, K, T, rr, sg))
    close(cat, "bs call", bc["price"], float(c), 1e-9, 1e-9); close(cat, "bs put", bp["price"], float(p), 1e-9, 1e-9)
    close(cat, "bs delta", bc["delta"], float(N.cdf(d1)), 1e-9, 1e-9); close(cat, "bs gamma", bc["gamma"], float(N.pdf(d1) / (S * sg * math.sqrt(T))), 1e-9)
    close(cat, "bs vega", bc["vega"], float(S * N.pdf(d1) * math.sqrt(T)), 1e-9)
    close(cat, "put-call parity", bc["price"] - bp["price"], S - K * math.exp(-rr * T), 1e-8)
    if c > 1e-4 and bc["vega"] > 1e-3:
        close(cat, "implied vol roundtrip", val('implied_vol("call", %r, %r, %r, %r, %r)' % (bc["price"], S, K, T, rr)), sg, 1e-5)

# ---------------------------------------------------------------- 4. data handling vs pandas
cat = "Tables (vs pandas)"
for trial in range(40):
    n = int(rng.integers(20, 400))
    df = pd.DataFrame({"g": rng.choice(list("abcde"), n), "h": rng.choice(["x", "y"], n), "v": np.round(rng.normal(100, 30, n), 2), "w": rng.integers(1, 50, n)})
    rows = df.to_dict("records")
    for r in rows: r["w"] = int(r["w"])
    it = run_src("group t by g, h into r\nsort r by g", t=rows)
    got = {(x["g"], x["h"]): x for x in it.globals.vars["r"]}; want = df.groupby(["g", "h"]).agg(count=("v", "size"), v=("v", "sum"), w=("w", "sum"))
    ok = len(got) == len(want) and all(got[k]["count"] == int(want.loc[k, "count"]) and abs(got[k]["v"] - want.loc[k, "v"]) < 1e-7 and got[k]["w"] == int(want.loc[k, "w"]) for k in got)
    rec(cat, "group by two columns", ok)
    for fn, pf in (("mean", "mean"), ("median", "median"), ("min", "min"), ("max", "max"), ("sum", "sum"), ("stdev", "std")):
        ag = val('aggregate(t, "g", "v", "%s")' % fn, t=rows); wn = df.groupby("g")["v"].agg(pf)
        rec(cat, "aggregate " + fn, all(abs(x[[k for k in x if k != "g"][0]] - wn[x["g"]]) < 1e-7 for x in ag))
    other = pd.DataFrame({"g": list("abc"), "boss": ["Ann", "Bob", "Cy"]}); it = run_src("join t with o by g", t=rows, o=other.to_dict("records"))
    mg = df.merge(other, on="g", how="left"); gj = it.globals.vars["t"]
    rec(cat, "left join", len(gj) == len(mg) and all((x["boss"] if x["boss"] != "" else None) == (None if pd.isna(m) else m) for x, m in zip(gj, mg["boss"])))
    it = run_src("unique t by g, h", t=rows); rec(cat, "unique", [(x["g"], x["h"]) for x in it.globals.vars["t"]] == list(df.drop_duplicates(["g", "h"])[["g", "h"]].itertuples(index=False, name=None)))
    it = run_src("sort t by v down", t=rows); rec(cat, "sort descending", [x["v"] for x in it.globals.vars["t"]] == sorted(df["v"], reverse=True))
    pv = val('pivot(t, "g", "h", "v")', t=rows); wp = df.pivot_table(index="g", columns="h", values="v", aggfunc="sum", fill_value=0)
    rec(cat, "pivot", all(abs(x["x"] - wp.loc[x["g"], "x"]) < 1e-7 and abs(x["y"] - wp.loc[x["g"], "y"]) < 1e-7 for x in pv if "x" in x))
    it = run_src("keep t where v > 100 and w < 25", t=rows); rec(cat, "keep with condition", len(it.globals.vars["t"]) == int(((df.v > 100) & (df.w < 25)).sum()))
    d = {x["column"]: x for x in val("describe(t)", t=rows)}; pdd = df.describe()
    rec(cat, "describe", all(abs(d[c][k] - pdd[c][pk]) < 1e-8 for c in ("v", "w") for k, pk in (("mean", "mean"), ("stdev", "std"), ("min", "min"), ("median", "50%"), ("p25", "25%"), ("p75", "75%"), ("max", "max"))))
    sq = val('sql("select g, h, count(*) as n, sum(v) as s from t group by g, h", "t", rows)', rows=rows)
    rec(cat, "sql group by", all(x["n"] == int(want.loc[(x["g"], x["h"]), "count"]) and abs(x["s"] - want.loc[(x["g"], x["h"]), "v"]) < 1e-7 for x in sq))

# ---------------------------------------------------------------- 5. models on real datasets vs scikit-learn
cat = "Models on real datasets"
def tab(X, y, names, ycol="y"): return [dict({n: float(X[i][j]) for j, n in enumerate(names)}, **{ycol: (y[i].item() if hasattr(y[i], "item") else y[i])}) for i in range(len(X))]
dia = datasets.load_diabetes(); names = ["x%d" % (i + 1) for i in range(10)]; t = tab(dia.data, dia.target, names)
m = val('fit_linear(t, "y", f)', t=t, f=names); sk = linear_model.LinearRegression().fit(dia.data, dia.target)
close(cat, "diabetes linear intercept", m["intercept"], float(sk.intercept_), 1e-9); close(cat, "diabetes linear r2", m["r2"], float(sk.score(dia.data, dia.target)), 1e-9)
for j in range(10): close(cat, "diabetes coef %d" % (j + 1), m["coefficients"][j], float(sk.coef_[j]), 1e-8)
A = np.column_stack([np.ones(442), dia.data]); cov = np.linalg.inv(A.T @ A) * np.sum((dia.target - sk.predict(dia.data)) ** 2) / (442 - 11)
pvals = 2 * stats.t.sf(abs(np.r_[sk.intercept_, sk.coef_] / np.sqrt(np.diag(cov))), 431)
for j in range(10): close(cat, "diabetes p-value %d" % (j + 1), m["p_values"][j], float(pvals[j + 1]), 1e-6)
bc = datasets.load_breast_cancer(); fb = list(bc.feature_names[:6]); Xb = bc.data[:, :6]; tb = tab(Xb, bc.target, [f.replace(" ", "_") for f in fb]); fnames = [f.replace(" ", "_") for f in fb]
parts = val("split_data(t, 0.3, 5)", t=tb); tr, te = parts["train"], parts["test"]
Xtr = np.array([[r[f] for f in fnames] for r in tr]); ytr = np.array([r["y"] for r in tr]); Xte = np.array([[r[f] for f in fnames] for r in te]); yte = np.array([r["y"] for r in te])
lm = val('fit_logistic(t, "y", f, 1)', t=tr, f=fnames); skl = linear_model.LogisticRegression(C=1.0, tol=1e-12, max_iter=5000).fit(Xtr, ytr)
for j in range(6): close(cat, "breast cancer logistic coef %d" % (j + 1), lm["coefficients"][j], float(skl.coef_[0][j]), 1e-4)
gp = val("predict(m, t)", m=lm, t=te); rec(cat, "breast cancer logistic predictions identical", gp == list(skl.predict(Xte)))
print("   breast cancer logistic test accuracy: Plain %.4f, scikit-learn %.4f" % (metrics.accuracy_score(yte, gp), skl.score(Xte, yte)))
for nm, ds in (("iris", datasets.load_iris()), ("wine", datasets.load_wine())):
    X, y = ds.data, ds.target; fnm = ["f%d" % (i + 1) for i in range(X.shape[1])]; tt = tab(X, y, fnm)
    pr = val("split_data(t, 0.3, 11)", t=tt); tr, te = pr["train"], pr["test"]
    Xtr = np.array([[r[f] for f in fnm] for r in tr]); ytr = np.array([r["y"] for r in tr]); Xte = np.array([[r[f] for f in fnm] for r in te]); yte = np.array([r["y"] for r in te])
    km = val('fit_knn(t, "y", f, 5)', t=tr, f=fnm); sc = preprocessing.StandardScaler().fit(Xtr); skn = neighbors.KNeighborsClassifier(5).fit(sc.transform(Xtr), ytr)
    rec(cat, nm + " knn predictions identical", val("predict(m, t)", m=km, t=te) == list(skn.predict(sc.transform(Xte))))
    tm = val('fit_tree(t, "y", f, 4)', t=tr, f=fnm); skt = tree.DecisionTreeClassifier(max_depth=4, random_state=0).fit(Xtr, ytr)
    rec(cat, nm + " tree training accuracy identical", abs(np.mean(np.array(val("predict(m, t)", m=tm, t=tr)) == ytr) - skt.score(Xtr, ytr)) < 1e-12)
    a_p, a_s = np.mean(np.array(val("predict(m, t)", m=tm, t=te)) == yte), skt.score(Xte, yte)
    seeds = [tree.DecisionTreeClassifier(max_depth=4, random_state=k).fit(Xtr, ytr).score(Xte, yte) for k in range(30)]  # ties are broken at random
    rec(cat, nm + " tree test accuracy inside scikit-learn's own seed-to-seed range", min(seeds) - 1e-9 <= a_p <= max(seeds) + 1e-9)
    print("   %s tree test accuracy: Plain %.3f, scikit-learn %.3f (range over 30 seeds %.3f to %.3f)" % (nm, a_p, a_s, min(seeds), max(seeds)))
    fm = val('fit_forest(t, "y", f, 80, 2, 8)', t=tr, f=fnm); skf = ensemble.RandomForestClassifier(80, max_depth=8, random_state=2).fit(Xtr, ytr)
    a_p, a_s = np.mean(np.array(val("predict(m, t)", m=fm, t=te)) == yte), skf.score(Xte, yte)
    rec(cat, nm + " forest test accuracy within 5 points", abs(a_p - a_s) <= 0.05); print("   %s forest test accuracy: Plain %.3f, scikit-learn %.3f" % (nm, a_p, a_s))
    cv = val('cross_validate(t, "y", f, "forest", 5, 3)', t=tt, f=fnm); scv = model_selection.cross_val_score(ensemble.RandomForestClassifier(50, max_depth=8, random_state=0), X, y, cv=model_selection.KFold(5, shuffle=True, random_state=3)).mean()
    rec(cat, nm + " forest 5-fold score within 5 points", abs(cv["score"] - scv) <= 0.05); print("   %s forest 5-fold: Plain %.3f, scikit-learn %.3f" % (nm, cv["score"], scv))
iris = datasets.load_iris(); ti = tab(iris.data, iris.target, ["a", "b", "c", "d"]); cm = val('kmeans(t, ["a","b","c","d"], 3, 1)', t=ti); skm = cluster.KMeans(3, n_init=10, random_state=0).fit(iris.data)
close(cat, "iris kmeans inertia", cm["inertia"], float(skm.inertia_), 1e-6); rec(cat, "iris kmeans clusters identical", metrics.adjusted_rand_score(skm.labels_, val("predict(m, t)", m=cm, t=ti)) == 1.0)
# metrics on real predictions
ya, yp = list(yte), val("predict(m, t)", m=fm, t=te)
close(cat, "accuracy", val("accuracy(a, b)", a=ya, b=yp), float(metrics.accuracy_score(ya, yp)), 1e-12)
bb = [int(v) for v in rng.integers(0, 2, 300)]; pp = [v if rng.random() < 0.8 else 1 - v for v in bb]; ss = [float(v) for v in np.round(rng.random(300), 2)]
for nm, f, sk_ in (("precision", "precision(a, b, 1)", metrics.precision_score), ("recall", "recall(a, b, 1)", metrics.recall_score), ("f1", "f1(a, b, 1)", metrics.f1_score)): close(cat, nm, val(f, a=bb, b=pp), float(sk_(bb, pp)), 1e-12)
close(cat, "auc with ties", val("auc(a, s, 1)", a=bb, s=ss), float(metrics.roc_auc_score(bb, ss)), 1e-12)

# ---------------------------------------------------------------- 6. file round trips
cat = "File round trips"
def mk_rows(n):
    words = ["caf\u00e9", "na\u00efve \u00fcber", "\u4e2d\u6587", "line\nbreak", 'say "hi"', "a,b;c", "  spaced  ", "plain", "emoji \U0001F600", "O'Brien"]
    return [{"id": i + 1, "word": words[int(rng.integers(0, len(words)))], "amount": float(round(rng.normal(1000, 400), 2)), "count": int(rng.integers(-50, 5000)), "note": "" if rng.random() < 0.2 else "n%d" % i} for i in range(n)]
def same_rows(a, b, text_exact=True):
    if len(a) != len(b): return False
    for x, y in zip(a, b):
        for k in x:
            u, v = x[k], y.get(k)
            if isinstance(u, float) or isinstance(v, float):
                if abs(u - v) > 1e-13 * max(1, abs(u)): return False
            elif u != v: return False
    return True
tmp = tempfile.mkdtemp()
for trial in range(12):
    rows = mk_rows(int(rng.integers(1, 120))); cols = list(rows[0])
    for ext in ("csv", "xlsx", "json", "jsonl", "db#t"):
        path = "f%d.%s" % (trial, ext)
        try:
            it = run_src('save t to "%s"\nload u from "%s"' % (path, path), base=tmp, t=rows); back = it.globals.vars["u"]
            rec(cat, "round trip ." + ext.split("#")[0], same_rows(rows, back))
        except Exception as e:
            rec(cat, "round trip ." + ext.split("#")[0], False); print("    error", ext, e)
# the stated precision limit: 14 significant digits when reading numbers from text files
v = 0.1234567890123456789; open(os.path.join(tmp, "p.csv"), "w").write("x\n%r\n" % v)
back = run_src('load t from "p.csv"', base=tmp).globals.vars["t"][0]["x"]; rec(cat, "precision kept to 14 significant digits", abs(back - v) / v < 1e-13, abs(back - v) / v)
shutil.rmtree(tmp, ignore_errors=True)

# ---------------------------------------------------------------- 7. date and number parsing, known answers
cat = "Parsing (known answers)"
for text, want in (("2024-03-05", "2024-03-05"), ("03/15/2024", "2024-03-15"), ("25/12/2024", "2024-12-25"), ("15 March 2024", "2024-03-15"), ("Mar 5, 2024", "2024-03-05"), ("2024-03-05T10:30:00", "2024-03-05"), ("5.3.2024", "2024-03-05"), ("20240305", "2024-03-05"), ("2/29/2024", "2024-02-29")):
    rec(cat, "date " + text, val("date(t)", t=text) == want)
rec(cat, "date 2/29/2023 is not a date", val("date(t)", t="2/29/2023") == "")
for text, want in (("$1,200.50", 1200.5), ("(50.00)", -50), ("1,234", 1234), ("-3.5", -3.5), (" 7 ", 7), ("\u20ac2,000", 2000)):
    rec(cat, "number " + text, val("number(t)", t=text) == want)
for text in ("1,5", "abc", "12abc", ""): rec(cat, "number %r is refused" % text, val("number(t, -1)", t=text) == -1)

# ---------------------------------------------------------------- report
print("\n%-30s %7s %7s %12s" % ("Area", "checks", "passed", "worst error"))
tot = bad = 0
for k, v in R.items():
    n, p = len(v), sum(1 for x in v if x[1]); worst = max((x[2] for x in v), default=0.0); tot += n; bad += n - p
    print("%-30s %7d %7d %12.2e" % (k, n, p, worst))
print("%-30s %7d %7d" % ("TOTAL", tot, tot - bad))
sys.exit(1 if bad else 0)
