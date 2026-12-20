"""Builds COOKBOOK.md and COOKBOOK.html. Every example is RUN and its real output is recorded.
   python tools/build_cookbook.py           builds both files
   python tools/build_cookbook.py --check   runs every example and checks that every word and function is covered (no files written)"""
import os, sys, re, json, html, shutil, tempfile, threading, http.server, random, importlib, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import plain

BOOK = []          # ("chapter", title, intro) | ("entry", dict) | ("text", title, body)
def chapter(title, intro=""): BOOK.append(("chapter", title, intro))
def text(title, body): BOOK.append(("text", title, body))
def e(name, what, code, form="", notes="", inputs=None, error=False, net=False, ai=False, shows=True):
    BOOK.append(("entry", dict(name=name, what=what, code=code.strip("\n"), form=form, notes=notes, inputs=inputs or [], error=error, net=net, ai=ai)))

SAMPLES = {
 "sales.csv": "month,region,amount,units\n2025-01-01,West,1200.50,10\n2025-01-01,East,800,8\n2025-02-01,West,1500,12\n2025-02-01,East,950.25,9\n2025-03-01,West,1700,14\n2025-03-01,East,1100,11\n2025-04-01,West,1650,13\n2025-04-01,East,1250,12\n2025-05-01,West,1800,15\n2025-05-01,East,1300,13\n2025-06-01,West,2100,17\n2025-06-01,East,1400,14\n",
 "customers.csv": "Customer ID,Full Name,Email,Phone,Signup Date,Country\n1, alice SMITH ,Alice@Example.com,(555) 123-4567,03/15/2024,USA\n2,bob jones,bob@example.com,555.987.6543,2024-03-20,USA\n3,Alice Smith,ALICE@example.com,5551234567,15 March 2024,USA\n4,carol white,,555-000-1111,not a date,UK\n5,dan brown,dan@example.com,,25/12/2024,UK\n",
 "orders.csv": 'order_id,customer_id,amount,region\nA1,1,"$1,200.50",West\nA2,2,300,East\nA3,2,(50.00),East\nA4,3,75.25,West\nA5,9,10,North\nA6,4,,West\n',
 "prices.csv": "date,stock,market\n2025-01-02,100,1000\n2025-01-03,102,1004\n2025-01-06,101,1001\n2025-01-07,105,1012\n2025-01-08,103,1006\n2025-01-09,108,1020\n2025-01-10,107,1018\n2025-01-13,111,1030\n2025-01-14,109,1022\n2025-01-15,114,1041\n2025-01-16,112,1036\n2025-01-17,118,1052\n",
 "tickets.csv": "id,message,category\n1,I was charged twice and want a refund,refund\n2,The app crashes on login - a bug,bug\n3,What are your opening hours?,other\n4,Please refund my broken item,refund\n5,Error bug when I export,bug\n6,Do you sell gift cards?,other\n",
 "articles.csv": "title,text\nRefund policy,Refunds are possible within 30 days of purchase if the item is unused. They go back to the original payment method within 5 business days.\nShipping times,Standard shipping takes 3 to 5 business days. Express shipping takes 1 to 2 business days. Orders over 50 dollars ship free.\nPassword reset,To reset your password open the login page and choose Forgot password. The link works for one hour.\nOpening hours,Support is open Monday to Friday from 9 am to 6 pm.\n",
}
def make_churn():
    r = random.Random(11); rows = ["tenure,spend,calls,plan,churned"]
    for i in range(80):
        ten, spend, calls, plan = r.randint(1, 60), round(r.uniform(20, 120), 2), r.randint(0, 6), r.choice(["basic", "standard", "premium"])
        z = -1.0 - 0.06 * ten + 0.45 * calls + (0.8 if plan == "basic" else 0)
        rows.append("%d,%s,%d,%s,%s" % (ten, spend, calls, plan, "yes" if z + r.gauss(0, 0.7) > -0.3 else "no"))
    return "\n".join(rows) + "\n"
SAMPLES["churn.csv"] = make_churn()

class Api:
    """A tiny local web service so the web examples run for real."""
    def __init__(self):
        outer = self; self.posts = []
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def reply(self, obj, status=200):
                b = json.dumps(obj).encode(); self.send_response(status); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            def do_GET(self):
                if self.path.startswith("/orders"):
                    pg = int(self.path.split("page=")[1]) if "page=" in self.path else 1
                    items = [{"id": i, "customer": {"name": "Customer %d" % i}, "total": 10 * i} for i in range((pg - 1) * 3 + 1, min(pg * 3, 7) + 1)]
                    self.reply({"items": items, "more": pg * 3 < 7})
                elif self.path.startswith("/data.csv"):
                    b = b"a,b\n1,x\n2,y\n"; self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
                else: self.reply({"error": "not found"}, 404)
            def do_POST(self):
                n = int(self.headers.get("Content-Length") or 0); body = json.loads(self.rfile.read(n) or b"null"); outer.posts.append(body); self.reply({"received": True, "echo": body})
        self.h = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); self.url = "http://127.0.0.1:%d" % self.h.server_address[1]
        threading.Thread(target=self.h.serve_forever, daemon=True).start()

def run_example(en, api):
    d = tempfile.mkdtemp()
    try:
        for n, c in SAMPLES.items(): open(os.path.join(d, n), "w", encoding="utf-8", newline="").write(c)
        src = en["code"].replace("https://api.example.com", api.url)
        out, feed = [], list(en["inputs"])
        def reader():
            if not feed: raise EOFError
            return feed.pop(0)
        old = {k: os.environ.get(k) for k in ("PLAIN_AI_PROVIDER",)}
        if en["ai"]: os.environ["PLAIN_AI_PROVIDER"] = "mock"
        try:
            it = plain.Interpreter(src, write=out.append, read=reader, base_dir=d, logger=lambda m: None, retry_wait=0, ai_limit=500, timeout=30)
            it.run(); return "\n".join(out).rstrip(), None
        except plain.PlainError as ex:
            msg = "Problem on line %s: %s" % (ex.line, ex.message) if ex.line else ex.message
            return ("\n".join(out) + ("\n" if out else "") + msg).rstrip(), msg
        finally:
            for k, v in old.items():
                if v is None: os.environ.pop(k, None)
                else: os.environ[k] = v
    finally: shutil.rmtree(d, ignore_errors=True)

def load_chapters():
    for mod in sorted(f[:-3] for f in os.listdir(os.path.join(HERE, "cookbook")) if f.startswith("ch") and f.endswith(".py")):
        m = importlib.import_module("cookbook." + mod); m.build(sys.modules[__name__])

def execute():
    api, failures = Api(), []
    for kind, *rest in BOOK:
        if kind != "entry": continue
        en = rest[0]; en["output"], err = run_example(en, api)
        if err and not en["error"]: failures.append((en["name"], err))
        if en["error"] and not err: failures.append((en["name"], "was expected to show an error but ran fine"))
    return failures

def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def coverage():
    code = "\n".join(rest[0]["code"] for kind, *rest in BOOK if kind == "entry")
    words = sorted(plain.KEYWORDS)
    missing = [w for w in words if not re.search(r"(?<![\w])%s(?![\w])" % w, code)]
    funcs = sorted(plain.BUILTINS)
    missing += [f + "()" for f in funcs if not re.search(r"(?<![\w])%s\(" % f, code)]
    return missing

def render_md(version):
    out = ["# The Plain Cookbook", "", "*Every command, with examples you can copy. Every example in this book was run, and the output shown is the real output (Plain %s).*" % version, ""]
    toc = ["## Contents", ""]; body = []; n = 0
    for kind, *rest in BOOK:
        if kind == "chapter":
            n += 1; toc.append("%d. [%s](#%s)" % (n, rest[0], slug(rest[0]))); body += ["", "# %s" % rest[0], ""] + ([rest[1], ""] if rest[1] else [])
        elif kind == "text":
            body += ["## %s" % rest[0], "", rest[1], ""]
        else:
            en = rest[0]; body += ["## %s" % en["name"], "", en["what"], ""]
            if en["form"]: body += ["**Form:** `%s`" % en["form"], ""]
            body += ["```plain", en["code"], "```", ""]
            if en["inputs"]: body += ["*(typed when it asks: %s)*" % ", ".join(en["inputs"]), ""]
            if en["net"]: body += ["*(The address `https://api.example.com` stands for a real web service. This run used a small local test service.)*", ""]
            if en["ai"]: body += ["*(Run with the FAKE `mock` model: its answers are not real. See chapter on AI.)*", ""]
            body += ["Output:", "", "```", en["output"] or "(nothing is printed)", "```", ""]
            if en["notes"]: body += [en["notes"], ""]
    return "\n".join(out + toc + [""] + body) + "\n"

CSS = "body{font:16px/1.55 system-ui,sans-serif;max-width:860px;margin:0 auto;padding:16px;color:#1f2937}h1{border-bottom:2px solid #2563eb;padding-bottom:4px;margin-top:2.2em}h2{margin-top:1.8em;color:#1d4ed8}pre{background:#f3f4f6;padding:10px;border-radius:6px;overflow-x:auto;font-size:14px}pre.out{background:#ecfdf5}code{background:#f3f4f6;padding:1px 4px;border-radius:4px}pre code{background:none;padding:0}table{border-collapse:collapse;display:block;overflow-x:auto}td,th{border:1px solid #d1d5db;padding:4px 8px}.note{color:#6b7280;font-size:14px}a{color:#2563eb}@media(prefers-color-scheme:dark){body{background:#111827;color:#e5e7eb}pre{background:#1f2937}pre.out{background:#064e3b}code{background:#1f2937}h2{color:#93c5fd}td,th{border-color:#374151}}"
def md_inline(t): return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(t)).replace("\n\n", "<br><br>")
def render_html(version):
    toc, body, n = [], [], 0
    for kind, *rest in BOOK:
        if kind == "chapter":
            n += 1; toc.append('<li><a href="#%s">%s</a></li>' % (slug(rest[0]), html.escape(rest[0]))); body.append('<h1 id="%s">%s</h1>%s' % (slug(rest[0]), html.escape(rest[0]), "<p>%s</p>" % md_inline(rest[1]) if rest[1] else ""))
        elif kind == "text": body.append('<h2>%s</h2><p>%s</p>' % (html.escape(rest[0]), md_inline(rest[1])))
        else:
            en = rest[0]; extra = []
            if en["inputs"]: extra.append("typed when it asks: " + ", ".join(en["inputs"]))
            if en["net"]: extra.append("the address https://api.example.com stands for a real web service; this run used a small local test service")
            if en["ai"]: extra.append("run with the FAKE mock model: its answers are not real")
            body.append('<h2 id="%s">%s</h2><p>%s</p>%s<pre><code>%s</code></pre>%s<p class="note">Output:</p><pre class="out"><code>%s</code></pre>%s' % (
                slug(en["name"]), html.escape(en["name"]), md_inline(en["what"]), ("<p><b>Form:</b> <code>%s</code></p>" % html.escape(en["form"])) if en["form"] else "", html.escape(en["code"]),
                ('<p class="note">(%s)</p>' % html.escape("; ".join(extra))) if extra else "", html.escape(en["output"] or "(nothing is printed)"), ("<p>%s</p>" % md_inline(en["notes"])) if en["notes"] else ""))
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Plain Cookbook</title><style>%s</style></head><body><h1 style="margin-top:0">The Plain Cookbook</h1><p><i>Every command, with examples you can copy. Every example was run and the output is real (Plain %s).</i></p><h2>Contents</h2><ol>%s</ol>%s</body></html>' % (CSS, version, "".join(toc), "".join(body))

def main():
    load_chapters(); failures = execute(); missing = coverage()
    entries = sum(1 for k, *_ in BOOK if k == "entry")
    for name, err in failures: print("BROKEN EXAMPLE:", name, "->", err)
    if missing: print("NOT COVERED:", ", ".join(missing))
    print("%d examples, %d broken, %d words/functions not covered" % (entries, len(failures), len(missing)))
    if "--check" in sys.argv: return 1 if failures or missing else 0
    if failures or missing: return 1
    open(os.path.join(ROOT, "COOKBOOK.md"), "w", encoding="utf-8").write(render_md(plain.__version__))
    open(os.path.join(ROOT, "COOKBOOK.html"), "w", encoding="utf-8").write(render_html(plain.__version__))
    print("written: COOKBOOK.md (%d KB), COOKBOOK.html (%d KB)" % (os.path.getsize(os.path.join(ROOT, "COOKBOOK.md")) // 1024, os.path.getsize(os.path.join(ROOT, "COOKBOOK.html")) // 1024)); return 0

if __name__ == "__main__": sys.exit(main())
