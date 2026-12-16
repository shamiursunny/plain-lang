"""Optional check: compares Plain's data science, statistics and machine learning with scikit-learn, scipy,
numpy and pandas.  Needs: pip install numpy scipy pandas scikit-learn
Run from the project folder:  python tests/validate_ml_stats.py"""
import os, sys, math, warnings, inspect
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats
from sklearn import datasets, metrics, linear_model, tree, ensemble, neighbors, cluster, preprocessing
import plain

def reference_logistic(unregularized=False, C=1.0, **kwargs):
    """Build a LogisticRegression reference across scikit-learn API generations.

    scikit-learn 1.10 removed the penalty argument and introduced alpha,
    where alpha=0 is unregularised and alpha=1/C preserves the old C scale.
    Older releases still use penalty=None and C.
    """
    params = inspect.signature(linear_model.LogisticRegression).parameters
    if "alpha" in params:
        kwargs["alpha"] = 0.0 if unregularized else 1.0 / C
    else:
        if unregularized:
            kwargs["penalty"] = None
        else:
            kwargs["C"] = C
    return linear_model.LogisticRegression(**kwargs)

def val(expr, **names):
    it = plain.Interpreter("set r to " + expr, write=lambda x: None)
    it.globals.vars.update(names); it.run(); return it.globals.vars["r"]
def table(X, y=None, ycol="y", names=None):
    names = names or ["x%d" % (i + 1) for i in range(X.shape[1])]
    rows = []
    for i in range(len(X)):
        r = {n: float(X[i][j]) for j, n in enumerate(names)}
        if y is not None: r[ycol] = y[i].item() if hasattr(y[i], "item") else y[i]
        rows.append(r)
    return rows
bad = []
def chk(name, got, want, tol=1e-8):
    ok = abs(got - want) <= tol * max(1.0, abs(want))
    if not ok: bad.append(name)
    print(("ok   " if ok else "FAIL "), name, got, want)
def same(name, ok):
    if not ok: bad.append(name)
    print(("ok   " if ok else "FAIL "), name)

rng = np.random.default_rng(11)
# ---- hypothesis tests and intervals
a, b = list(rng.normal(10, 2, 40)), list(rng.normal(11, 3, 55))
r = val("ttest(a, b)", a=a, b=b); w = stats.ttest_ind(a, b, equal_var=False)
chk("ttest t", r["t"], w.statistic); chk("ttest p", r["p"], w.pvalue, 1e-7); chk("ttest df", r["df"], w.df)
r = val("ab_test(120, 1000, 150, 1000)"); p1, p2, pp = .12, .15, 270 / 2000
z = (p2 - p1) / math.sqrt(pp * (1 - pp) * (2 / 1000)); chk("ab z", r["z"], z); chk("ab p", r["p"], 2 * stats.norm.sf(abs(z)), 1e-7)
x = list(rng.choice(["a", "b", "c"], 300)); y = [("yes" if rng.random() < (.3 if v == "a" else .5) else "no") for v in x]
r = val("chi_square(x, y)", x=x, y=y); ct = pd.crosstab(pd.Series(x), pd.Series(y)); c2 = stats.chi2_contingency(ct, correction=False)
chk("chi2", r["chi2"], c2[0], 1e-7); chk("chi2 p", r["p"], c2[1], 1e-6); same("chi2 df", r["df"] == c2[2])
chk("cramers v", r["cramers_v"], math.sqrt(c2[0] / (300 * (min(ct.shape) - 1))), 1e-7)
r = val("ci_mean(a, 0.9)", a=a); lo, hi = stats.t.interval(0.9, len(a) - 1, loc=np.mean(a), scale=stats.sem(a))
chk("ci low", r["low"], lo, 1e-8); chk("ci high", r["high"], hi, 1e-8)
# ---- describing data
df = pd.DataFrame({"a": rng.normal(5, 2, 200), "b": rng.integers(0, 50, 200).astype(float), "g": rng.choice(list("xyz"), 200)})
rows = df.to_dict("records"); d = {r["column"]: r for r in val("describe(t)", t=rows)}; pdd = df.describe()
for c in ("a", "b"):
    for k, pk in (("mean", "mean"), ("stdev", "std"), ("min", "min"), ("p25", "25%"), ("median", "50%"), ("p75", "75%"), ("max", "max")):
        chk("describe %s %s" % (c, k), d[c][k], pdd[c][pk], 1e-9)
h = val("histogram(a, 8)", a=list(df["a"])); counts, edges = np.histogram(df["a"], bins=8)
same("histogram counts", [r["count"] for r in h] == list(counts)); chk("histogram first edge", h[0]["bin_start"], edges[0]); chk("histogram last edge", h[-1]["bin_end"], edges[-1])
c = val("counts(a)", a=list(df["g"])); vc = df["g"].value_counts()
same("counts", {r["value"]: r["count"] for r in c} == dict(vc))
for fn, pf in (("mean", "mean"), ("median", "median"), ("sum", "sum"), ("max", "max"), ("stdev", "std")):
    ag = val('aggregate(t, "g", "b", "%s")' % fn, t=rows); want = df.groupby("g")["b"].agg(pf)
    same("aggregate " + fn, all(abs(r[list(r)[1]] - want[r["g"]]) < 1e-9 for r in ag))
du = val('dummies(t, "g")', t=rows); gd = pd.get_dummies(df["g"]).astype(int)
same("dummies", all(du[i]["g_" + v] == gd.iloc[i][v] for i in range(len(du)) for v in "xyz"))
# ---- linear regression and ridge
X, y = datasets.make_regression(n_samples=300, n_features=4, noise=15, random_state=3)
t = table(X, y); m = val('fit_linear(t, "y", ["x1","x2","x3","x4"])', t=t); sk = linear_model.LinearRegression().fit(X, y)
chk("linear intercept", m["intercept"], sk.intercept_, 1e-9)
for i in range(4): chk("linear coef %d" % (i + 1), m["coefficients"][i], sk.coef_[i], 1e-9)
chk("linear r2", m["r2"], sk.score(X, y), 1e-9)
A = np.column_stack([np.ones(300), X]); cov = np.linalg.inv(A.T @ A) * (np.sum((y - sk.predict(X)) ** 2) / (300 - 5))
tv = np.r_[sk.intercept_, sk.coef_] / np.sqrt(np.diag(cov)); pv = 2 * stats.t.sf(abs(tv), 295)
for i in range(4): chk("linear p-value %d" % (i + 1), m["p_values"][i] if m["p_values"][i] != "" else 0, pv[i + 1], 1e-6)
chk("linear adj r2", m["adj_r2"], 1 - (1 - sk.score(X, y)) * 299 / 295, 1e-9)
rm = val('fit_linear(t, "y", ["x1","x2","x3","x4"], 5)', t=t); rs = linear_model.Ridge(alpha=5).fit(X, y)
chk("ridge intercept", rm["intercept"], rs.intercept_, 1e-9); chk("ridge coef 2", rm["coefficients"][1], rs.coef_[1], 1e-9)
pr = val("predict(m, t)", m=m, t=t); chk("linear predict", pr[7], sk.predict(X)[7], 1e-9)
# ---- logistic regression
Xc, yc = datasets.make_classification(n_samples=400, n_features=4, n_informative=3, n_redundant=0, random_state=5)
tc = table(Xc, yc); lm = val('fit_logistic(t, "y", ["x1","x2","x3","x4"])', t=tc)
sl = reference_logistic(unregularized=True, tol=1e-12, max_iter=1000).fit(Xc, yc)
chk("logistic intercept", lm["intercept"], sl.intercept_[0], 1e-5)
for i in range(4): chk("logistic coef %d" % (i + 1), lm["coefficients"][i], sl.coef_[0][i], 1e-5)
pp = val("probability(m, t)", m=lm, t=tc); chk("logistic probability", pp[3], sl.predict_proba(Xc)[3][1], 1e-6)
same("logistic labels", val("predict(m, t)", m=lm, t=tc) == list(sl.predict(Xc)))
lm2 = val('fit_logistic(t, "y", ["x1","x2","x3","x4"], 2)', t=tc); sl2 = reference_logistic(C=0.5, tol=1e-12, max_iter=1000).fit(Xc, yc)
chk("logistic penalty coef", lm2["coefficients"][0], sl2.coef_[0][0], 1e-5)
# ---- trees, forests, neighbours
Xt, yt = datasets.make_classification(n_samples=500, n_features=6, n_informative=4, n_redundant=0, n_classes=3, n_clusters_per_class=1, random_state=9)
tt = table(Xt, yt); feats = '["x1","x2","x3","x4","x5","x6"]'
parts = val("split_data(t, 0.3, 4)", t=tt); train, test = parts["train"], parts["test"]
Xtr, ytr = np.array([[r["x%d" % j] for j in range(1, 7)] for r in train]), np.array([r["y"] for r in train])
Xte, yte = np.array([[r["x%d" % j] for j in range(1, 7)] for r in test]), np.array([r["y"] for r in test])
same("split sizes", len(train) + len(test) == 500 and len(test) == 150)
same("split disjoint", not ({tuple(r.values()) for r in train} & {tuple(r.values()) for r in test}))
tm = val('fit_tree(t, "y", %s, 5)' % feats, t=train); skt = tree.DecisionTreeClassifier(max_depth=5, random_state=0).fit(Xtr, ytr)
# Equally good splits are chosen at random by scikit-learn (it disagrees with itself across seeds), so compare what is not arbitrary
same("tree root split matches scikit-learn", tm["tree"]["feature"] == "x%d" % (skt.tree_.feature[0] + 1) and abs(tm["tree"]["threshold"] - skt.tree_.threshold[0]) < 1e-6)  # scikit-learn stores float32
same("tree training accuracy matches scikit-learn", abs(np.mean(np.array(val("predict(m, t)", m=tm, t=train)) == ytr) - skt.score(Xtr, ytr)) < 1e-12)
def leaf_count(n): return 1 if n.get("leaf") else leaf_count(n["left"]) + leaf_count(n["right"])
same("tree size matches scikit-learn", leaf_count(tm["tree"]) == skt.tree_.n_leaves)
same("tree test accuracy within 3 points of scikit-learn", abs(np.mean(np.array(val("predict(m, t)", m=tm, t=test)) == yte) - skt.score(Xte, yte)) <= 0.03)
same("tree classes", tm["classes"] == [0, 1, 2])
Xr, yr = datasets.make_regression(n_samples=400, n_features=5, noise=10, random_state=2); tr_ = table(Xr, yr)
rt = val('fit_tree(t, "y", ["x1","x2","x3","x4","x5"], 4, 5)', t=tr_); skr = tree.DecisionTreeRegressor(max_depth=4, min_samples_leaf=5, random_state=0).fit(Xr, yr)
pr = np.array(val("predict(m, t)", m=rt, t=tr_)); same("regression tree identical to scikit-learn", np.allclose(pr, skr.predict(Xr), atol=1e-8))
fm = val('fit_forest(t, "y", %s, 60, 1, 8)' % feats, t=train); fp = val("predict(m, t)", m=fm, t=test)
skf = ensemble.RandomForestClassifier(n_estimators=60, max_depth=8, random_state=1).fit(Xtr, ytr)
a_ours, a_sk = metrics.accuracy_score(yte, fp), skf.score(Xte, yte); print("forest accuracy ours %.3f vs scikit-learn %.3f" % (a_ours, a_sk))
same("forest within 5 points of scikit-learn", a_ours >= a_sk - 0.05)
same("forest repeatable", val("predict(m, t)", m=val('fit_forest(t, "y", %s, 60, 1, 8)' % feats, t=train), t=test) == fp)
km = val('fit_knn(t, "y", %s, 7)' % feats, t=train); sc = preprocessing.StandardScaler().fit(Xtr)
skk = neighbors.KNeighborsClassifier(n_neighbors=7).fit(sc.transform(Xtr), ytr)
same("knn identical to scikit-learn", val("predict(m, t)", m=km, t=test) == list(skk.predict(sc.transform(Xte))))
# ---- clustering
Xb, yb = datasets.make_blobs(n_samples=300, centers=4, cluster_std=0.8, random_state=7); tb = table(Xb)
cm = val('kmeans(t, ["x1","x2"], 4, 3)', t=tb); skm = cluster.KMeans(n_clusters=4, n_init=10, random_state=0).fit(Xb)
chk("kmeans inertia", cm["inertia"], skm.inertia_, 1e-6)
same("kmeans clusters match scikit-learn", metrics.adjusted_rand_score(skm.labels_, val("predict(m, t)", m=cm, t=tb)) == 1.0)
same("kmeans sizes", sorted(cm["sizes"]) == sorted(np.bincount(skm.labels_)))
# ---- metrics
yt_ = list(rng.integers(0, 2, 200)); yp_ = [v if rng.random() < .8 else 1 - v for v in yt_]; sc_ = list(rng.random(200))
chk("accuracy", val("accuracy(a, b)", a=yt_, b=yp_), metrics.accuracy_score(yt_, yp_)); chk("precision", val("precision(a, b, 1)", a=yt_, b=yp_), metrics.precision_score(yt_, yp_))
chk("recall", val("recall(a, b, 1)", a=yt_, b=yp_), metrics.recall_score(yt_, yp_)); chk("f1", val("f1(a, b, 1)", a=yt_, b=yp_), metrics.f1_score(yt_, yp_))
chk("auc", val("auc(a, s, 1)", a=yt_, s=sc_), metrics.roc_auc_score(yt_, sc_)); sc2 = [float(v) for v in np.round(sc_, 1)]
chk("auc with ties", val("auc(a, s, 1)", a=yt_, s=sc2), metrics.roc_auc_score(yt_, sc2))
cf = val("confusion(a, b)", a=yt_, b=yp_); skc = metrics.confusion_matrix(yt_, yp_)
same("confusion", [r["count"] for r in cf] == list(skc.ravel()))
ya, yb_ = list(rng.normal(0, 3, 100)), list(rng.normal(0, 3, 100))
chk("mae", val("mae(a, b)", a=ya, b=yb_), metrics.mean_absolute_error(ya, yb_)); chk("rmse", val("rmse(a, b)", a=ya, b=yb_), math.sqrt(metrics.mean_squared_error(ya, yb_)))
chk("r2_score", val("r2_score(a, b)", a=ya, b=yb_), metrics.r2_score(ya, yb_))
# ---- SQL on tables
sq = val('sql("select g, count(*) as n, avg(b) as mean_b from t group by g order by g", "t", rows)', rows=rows); want = df.groupby("g")["b"].agg(["count", "mean"])
same("sql group by", all(r["n"] == want.loc[r["g"], "count"] and abs(r["mean_b"] - want.loc[r["g"], "mean"]) < 1e-9 for r in sq))
print("FAILURES:", bad)
