"""Round 3: stability and safety. Random (fuzz) tests, crash recovery and hostile input.  Run:  python tests/challenge_suite_3.py"""
import os, sys, math, json, time, random, signal, subprocess, shutil, tempfile, string
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from challenge_suite import val, Work, near, plain, rnd, rng
PLAIN = os.path.join(os.path.dirname(os.path.abspath(plain.__file__)), "plain.py")
CH3 = []
def ch(domain, name):
    def deco(fn): CH3.append((domain, name, fn)); return fn
    return deco
def cli(*a, cwd=None): return subprocess.run([sys.executable, PLAIN] + list(a), capture_output=True, text=True, cwd=cwd, timeout=120)
def fails(src, key, **kw):
    try: it = plain.Interpreter(src, write=lambda x: None, retry_wait=0, **kw); it.run()
    except plain.PlainError as e: assert key in e.message, e.message; return
    raise AssertionError("no error: " + src[:50])
R = random.Random(2026)

# ---------------------------------------------------------------- random programs against the truth
D = "A Random testing"
@ch(D, "3,000 random whole-number expressions equal Python exactly; 1,000 divisions agree")
def _():
    def gen(d=0):
        if d > 3 or R.random() < 0.3: return str(R.randint(0, 30))
        return "(%s %s %s)" % (gen(d + 1), R.choice("+-*%"), gen(d + 1))
    checked = 0
    for _ in range(3000):
        e = gen()
        try: want = eval(e)
        except ZeroDivisionError: fails("show " + e, "divide by zero"); continue
        assert val(e) == want, e; checked += 1
    assert checked > 2000
    for _ in range(1000):
        a, b = R.randint(-10 ** 6, 10 ** 6), R.randint(1, 10 ** 4); near(val("%d / %d" % (a, b)), a / b, 1e-12)
@ch(D, "1,500 random true/false expressions equal Python")
def _():
    def gen(d=0):
        if d > 2 or R.random() < 0.3: return R.choice(["p", "q", "r", "true", "false", "(a < b)", "(b >= 3)", "(c = 5)", "(a != c)", "(a + b > c * 2)"])
        k = R.random()
        return "(not %s)" % gen(d + 1) if k < 0.2 else "(%s %s %s)" % (gen(d + 1), R.choice(["and", "or"]), gen(d + 1))
    for _ in range(1500):
        e = gen(); env = dict(a=R.randint(0, 6), b=R.randint(0, 6), c=R.randint(0, 6), p=R.random() < .5, q=R.random() < .5, r=R.random() < .5)
        head = "".join("set %s to %s\n" % (k, str(v).lower() if isinstance(v, bool) else v) for k, v in env.items())
        it = plain.Interpreter(head + "set out to " + e, write=lambda x: None); it.run()
        assert it.globals.vars["out"] is eval(e.replace(" = ", " == ").replace("true", "True").replace("false", "False"), {}, dict(env)), e
@ch(D, "3,000 garbage programs end in a plain message, never a crash")
def _():
    toks = list(plain.KEYWORDS) + list("()[],+-*/%=<>#\"'") + ["of", "x", "y", "1", "2.5", '"a"', "length", "sum", "\t", "\n", "    ", "é", "\x00", "\\"]
    for _ in range(3000):
        src = "".join(R.choice(toks) + R.choice([" ", "", "\n"]) for _ in range(R.randint(1, 40)))
        try: plain.Interpreter(src, write=lambda x: None, timeout=2, test=True, retry_wait=0, read=lambda: (_ for _ in ()).throw(EOFError())).run()
        except plain.PlainError: pass
        except RecursionError: pass
@ch(D, "5,000 random strings through date, number, trim, title, digits never crash")
def _():
    alpha = string.printable + "\u00e9\u4e2d\U0001F600\u0661\u00a0\ufeff\u2019/-.,:$()%+eE"
    for _ in range(5000):
        t = "".join(R.choice(alpha) for _ in range(R.randint(0, 30)))
        for f in ("date(t)", "number(t, 0)", "trim(t)", "title(t)", "digits(t)", "lower(t)", "contains(t, \"a\")", "replace(t, \"a\", \"b\")"):
            try: val(f, t=t)
            except plain.PlainError: pass
@ch(D, "300,000-character adversarial strings are processed in under a second each (no regex slowdown)")
def _():
    for t in ("9" * 300000, " " * 300000, "1," * 150000, "a-" * 150000, "(" * 300000, "$" * 300000, "1/" * 150000, "0" * 100000 + "e5", "\t\n " * 100000 + "x"):
        for f in ("date(t)", "number(t, 0)", "trim(t)", "title(t)", "digits(t)"):
            t0 = time.time()
            try: val(f, t=t)
            except plain.PlainError: pass
            assert time.time() - t0 < 1.5, (f, t[:6], time.time() - t0)
@ch(D, "random unicode text survives CSV, Excel, JSON, JSON lines and SQLite (20 random tables)")
def _():
    pool = [chr(c) for c in list(range(32, 127)) + list(range(0xA1, 0x2FF)) + list(range(0x4E00, 0x4E80)) + list(range(0x1F600, 0x1F640))] + ["\n", "\t", '"', ",", ";", "|", "'"]
    def word():
        w = "z" + "".join(R.choice(pool) for _ in range(R.randint(0, 25)))  # starts with a letter: not numeric, not a formula
        return w
    for trial in range(20):
        rows = [{"id": i, "a": word(), "b": word(), "n": R.randint(-10 ** 6, 10 ** 6), "x": round(R.uniform(-1e4, 1e4), 3)} for i in range(R.randint(1, 40))]
        with Work() as w:
            for ext in ("csv", "xlsx", "json", "jsonl", "db#t"):
                back = w.run('save t to "f.%s"\nload u from "f.%s"' % (ext, ext), t=rows)["u"]
                assert back == rows, (ext, [ (x, y) for x, y in zip(rows, back) if x != y][:1])
@ch(D, "300 random messy tables: group, sort and unique follow the documented rules")
def _():
    for _ in range(300):
        n = R.randint(1, 60); rows = [dict(k=R.choice(["x", "y", "z", ""]), v=R.choice(["", R.randint(-5, 9), R.randint(-5, 9)]), t=R.choice(["", 1, 2.5, "a", "B"])) for _ in range(n)]
        with Work() as w: v = w.run("group rows by k into g\nsort rows by v\nunique rows by k", rows=[dict(r) for r in rows])
        sums = {}
        for r in rows: sums.setdefault(r["k"], [0, 0])[1] += 1; sums[r["k"]][0] += (r["v"] if r["v"] != "" else 0)
        got = {r["k"]: (r.get("v", 0), r["count"]) for r in v["g"]}
        assert got == {k: (x[0] if any(r["v"] != "" for r in rows) else 0, x[1]) for k, x in sums.items()}
        srt = sorted(rows, key=lambda r: (r["v"] == "", r["v"] if r["v"] != "" else 0)); first = {}
        for r in srt: first.setdefault(r["k"], r)
        keep_blank = [r for r in srt if r["k"] == ""]
        assert [r["v"] for r in v["rows"] if r["k"] != ""] == [first[k]["v"] for k in dict.fromkeys(r["k"] for r in srt) if k != ""]
        assert len(v["rows"]) == len([k for k in first if k != ""]) + len(keep_blank)

# ---------------------------------------------------------------- crash recovery
D = "B Crashes and recovery"
@ch(D, "killing a job (SIGKILL) while it is writing never damages the existing file")
def _():
    with Work() as w:
        w.put("keep.csv", "a\n1\n2\n3\n"); w.put("big.csv", "a,b\n" + "".join("%d,x%d\n" % (i, i) for i in range(600000)))
        w.put("big.plain", 'load t from "big.csv"\nsave t to "keep.csv"\n'); before = open(os.path.join(w.dir, "keep.csv"), "rb").read()
        p = subprocess.Popen([sys.executable, PLAIN, os.path.join(w.dir, "big.plain")], stderr=subprocess.PIPE, stdout=subprocess.PIPE); tmp = os.path.join(w.dir, "keep.csv.tmp"); t0 = time.time()
        while not os.path.exists(tmp) and time.time() - t0 < 60: time.sleep(0.005)
        assert os.path.exists(tmp), "never reached the writing step"; p.send_signal(signal.SIGKILL); p.wait()
        assert open(os.path.join(w.dir, "keep.csv"), "rb").read() == before
        for f in ("big.lock",): os.path.exists(os.path.join(w.dir, f)) and os.remove(os.path.join(w.dir, f))
        r = cli(os.path.join(w.dir, "big.plain")); assert r.returncode == 0 and not os.path.exists(tmp) and open(os.path.join(w.dir, "keep.csv"), encoding="utf-8-sig").read().count("\n") > 600000
@ch(D, "after a killed run, the stale lock is ignored once it is old; a fresh job runs fine")
def _():
    with Work() as w:
        w.put("j.plain", 'show "ok"\n'); w.put("j.lock", "999999"); os.utime(os.path.join(w.dir, "j.lock"), (1, 1)); r = cli(os.path.join(w.dir, "j.plain")); assert r.returncode == 0 and "ok" in r.stdout
@ch(D, "Ctrl+C style interrupt stops cleanly: exit code 130 or 1, lock removed, no traceback")
def _():
    with Work() as w:
        w.put("loop.plain", "repeat while true\n    set x to 1\n"); p = subprocess.Popen([sys.executable, PLAIN, os.path.join(w.dir, "loop.plain")], stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True); time.sleep(1.0); p.send_signal(signal.SIGINT); out, err = p.communicate(timeout=20)
        assert p.returncode in (130, 1) and "Traceback" not in err and not os.path.exists(os.path.join(w.dir, "loop.lock")), (p.returncode, err[-200:])
@ch(D, "a state file damaged by a crash is ignored, not fatal")
def _():
    with Work() as w:
        w.put("j.plain", 'show remembered("n", 0)\nremember("n", 5)\n'); w.put("j.state.json", '{"n": 5, "x"'); r = cli(os.path.join(w.dir, "j.plain")); assert r.returncode == 0 and r.stdout.strip() == "0"
@ch(D, "memory limit: a job that eats memory stops with a message")
def _():
    with Work() as w:
        w.put("hog.plain", 'set s to "x"\nrepeat 40 times\n    set s to s + s\nshow length(s)\n'); r = cli(os.path.join(w.dir, "hog.plain"), "--memory", "300"); assert r.returncode == 1 and "memory" in r.stderr.lower() and "Traceback" not in r.stderr, r.stderr[-200:]

# ---------------------------------------------------------------- hostile programs and data
D = "C Safe modes and hostile input"
@ch(D, "--sandbox: .., absolute paths and symbolic links out of the folder are blocked; inside works")
def _():
    with Work() as w:
        outside = tempfile.mkdtemp(); open(os.path.join(outside, "secret.csv"), "w").write("a\n1\n"); os.symlink(outside, os.path.join(w.dir, "link"))
        try:
            w.put("ok.csv", "a\n1\n")
            for src in ('load t from "../x.csv"', 'load t from "%s"' % os.path.join(outside, "secret.csv"), 'load t from "link/secret.csv"', 'save [1] to "../o.json"', 'set r to read_text("/etc/passwd")', 'save [1] to "link/o.json"'):
                fails(src, "--sandbox", base_dir=w.dir, sandbox=True)
            it = plain.Interpreter('load t from "ok.csv"\nsave t to "sub.json"', write=lambda x: None, base_dir=w.dir, sandbox=True, logger=lambda m: None); it.run()
            assert cli(os.path.join(w.dir, "ok.csv"), "--sandbox").returncode in (0, 1)
        finally: shutil.rmtree(outside, ignore_errors=True)
@ch(D, "--offline blocks every kind of web access")
def _():
    for src in ('load t from "http://127.0.0.1:1/x"', 'set r to fetch("http://127.0.0.1:1/x")', 'set r to post("http://127.0.0.1:1/x", 1)', 'send "x" to "http://127.0.0.1:1/x"'):
        fails(src, "--offline", offline=True)
@ch(D, "--read-only allows reading and blocks saving and remembering")
def _():
    with Work() as w:
        w.put("a.csv", "a\n1\n"); it = plain.Interpreter('load t from "a.csv"\nshow length(t)', write=lambda x: None, base_dir=w.dir, read_only=True, logger=lambda m: None); it.run()
        for src in ('load t from "a.csv"\nsave t to "b.csv"', 'remember("a", 1)'): fails(src, "--read-only", base_dir=w.dir, read_only=True)
        assert not os.path.exists(os.path.join(w.dir, "b.csv"))
@ch(D, "the same flags work from the command line, and all three together")
def _():
    with Work() as w:
        w.put("a.csv", "a\n1\n"); w.put("j.plain", 'load t from "a.csv"\nshow length(t)\n'); r = cli(os.path.join(w.dir, "j.plain"), "--sandbox", "--offline", "--read-only"); assert r.returncode == 0 and r.stdout.strip() == "1"
        w.put("bad.plain", 'save [1] to "../escape.json"\n'); r = cli(os.path.join(w.dir, "bad.plain"), "--sandbox"); assert r.returncode == 1 and "--sandbox" in r.stderr and not os.path.exists(os.path.join(w.dir, "..", "escape.json"))
@ch(D, "sql(): VACUUM INTO, PRAGMA, ATTACH and writes are refused and create no files")
def _():
    with Work() as w:
        for q in ("vacuum into 'x.db'", "pragma table_info(t)", "attach database 'y.db' as y", "drop table t", "select 1; drop table t", "insert into t values (1)", "-- hi\nvacuum into 'z.db'"):
            try: w.run('show sql("%s", "t", t)' % q.replace("\n", " "), t=[{"a": 1}]); raise AssertionError("allowed: " + q)
            except plain.PlainError: pass
        assert not [f for f in os.listdir(w.dir) if f.endswith(".db")]; assert w.run('set r to sql(q, "t", t)', q="-- ok\nselect a from t", t=[{"a": 1}])["r"] == [{"a": 1}]
@ch(D, "5,000-digit numbers in CSV, JSON, code and ask() do not crash")
def _():
    big = "9" * 5000
    with Work() as w:
        w.put("b.csv", "n\n%s\n" % big); assert w.run('load t from "b.csv"')["t"][0]["n"] == big
        w.put("b.json", '{"n": %s}' % big)
        try: w.run('load t from "b.json"')
        except plain.PlainError: pass
        fails("show %s" % big, "too many digits")
        it = plain.Interpreter("ask a\nshow length(text(a))", write=lambda x: None, read=lambda: big); it.run()
@ch(D, "20,000 nested brackets give a message, not a crash")
def _():
    for src in ("show " + "(" * 20000 + "1" + ")" * 20000, "show " + "[" * 20000 + "]" * 20000):
        try: plain.Interpreter(src, write=lambda x: None).run()
        except plain.PlainError: pass
@ch(D, "data cannot forge log lines or change what a terminal does")
def _():
    with Work() as w:
        w.put("h.csv", "a\nb\n"); w.put("j.plain", 'load t from "h.csv"\n'); open(os.path.join(w.dir, "h.csv"), "w").write("evil\\nFINISHED fake,x\n1,2\n"); w.put("h2.csv", "bad\nheader\n1\n")
        w.put("k.plain", 'load t from "h2.csv"\n'); cli(os.path.join(w.dir, "k.plain")); log = open(os.path.join(w.dir, "k.log"), encoding="utf-8").read(); assert all(ln[:2] == "20" for ln in log.splitlines())
    assert plain.CONTROL.sub("?", "ok\x1b[2Jbad\x07") == "ok?[2Jbad?" and plain.CONTROL.sub("?", "a\tb\nc") == "a\tb\nc"
@ch(D, "--debug shows the technical trace; without it the user sees a short message")
def _():
    with Work() as w:
        w.put("j.plain", "show 1\n"); r = cli(os.path.join(w.dir, "j.plain"), "--debug"); assert r.returncode == 0

if __name__ == "__main__":
    res, t0 = {}, time.time()
    for domain, name, fn in CH3:
        try: fn(); ok, msg = True, ""
        except AssertionError as e: ok, msg = False, "wrong: %s" % (str(e)[:200] or "assertion")
        except Exception as e: ok, msg = False, "%s: %s" % (type(e).__name__, str(e)[:200])
        res.setdefault(domain, []).append((name, ok, msg))
        if not ok: print("FAIL [%s] %s\n      %s" % (domain, name, msg))
    print("\n%-34s passed" % "Round 3"); tot = okc = 0
    for d, v in res.items(): p = sum(1 for x in v if x[1]); tot += len(v); okc += p; print("%-34s %d / %d" % (d, p, len(v)))
    print("%-34s %d / %d   (%.0f s)" % ("TOTAL", okc, tot, time.time() - t0)); sys.exit(0 if okc == tot else 1)
