"""Builds the Plain Manual as PDF, Word (docx) and HTML. Every example is RUN; the output in the book is the real output.
   python tools/build_manual.py            writes Plain-Manual.pdf / .docx / .html into the project folder
   python tools/build_manual.py --check    runs every example only"""
import os, sys, re, html, textwrap, importlib, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import plain, build_cookbook as cb

B = []   # blocks
def part(t, lead=""): B.append(dict(k="part", t=t, lead=lead))
def chapter(t, lead=""): B.append(dict(k="chapter", t=t, lead=lead))
def h(t): B.append(dict(k="h", t=t))
def p(t): B.append(dict(k="p", t=t))
def bullets(items): B.append(dict(k="bullets", items=items))
def steps(items): B.append(dict(k="steps", items=items))
def tip(t): B.append(dict(k="tip", t=t))
def warn(t): B.append(dict(k="warn", t=t))
def note(t): B.append(dict(k="note", t=t))
def table(head, rows, widths=None): B.append(dict(k="table", head=head, rows=rows, widths=widths))
def ex(code, inputs=None, error=False, net=False, ai=False, name="example", show=True):
    B.append(dict(k="ex", code=code.strip("\n"), inputs=inputs or [], error=error, net=net, ai=ai, name=name, show=show))
EXN = {"n": 0, "chapter": 0}
def exercise(q, answer, inputs=None, hint="", error=False, ai=False, net=False):
    B.append(dict(k="exercise", q=q, answer=answer.strip("\n"), inputs=inputs or [], hint=hint, error=error, ai=ai, net=net))
def errdoc(code, why, fix, inputs=None): B.append(dict(k="err", code=code.strip("\n"), why=why, fix=fix, inputs=inputs or []))
def term(t, d): B.append(dict(k="term", t=t, d=d))
def fdesc(name, d): FDESC[name] = d
FDESC = {}

def load():
    d = os.path.join(HERE, "manual")
    for f in sorted(x for x in os.listdir(d) if x.startswith("m") and x.endswith(".py")):
        importlib.import_module("manual." + f[:-3]).build(sys.modules[__name__])

def execute():
    api, bad, n, ch = cb.Api(), [], 0, 0
    for b in B:
        if b["k"] == "chapter": ch += 1; n = 0
        if b["k"] == "exercise": n += 1; b["num"] = "%d.%d" % (ch, n)
        if b["k"] == "err":
            out, err = cb.run_example(dict(code=b["code"], inputs=b["inputs"], ai=False, net=False, name="error"), api)
            b["msg"] = re.sub(r"^Problem on line \d+: ", "", err or "")
            if not err: bad.append(("error example", "did not give an error: " + b["code"][:40]))
        if b["k"] in ("ex", "exercise"):
            code = b["code"] if b["k"] == "ex" else b["answer"]
            en = dict(code=code, inputs=b["inputs"], ai=b.get("ai", False), net=b.get("net", False), name=b.get("name", b.get("num", "?")))
            out, err = cb.run_example(en, api); b["out"] = out or "(nothing is printed)"
            if b["k"] == "ex" and b["show"]: pass
            if err and not b["error"]: bad.append((b.get("name", b.get("num")), err))
            if b["error"] and not err: bad.append((b.get("name", b.get("num")), "expected an error"))
    return bad

def coverage():
    code = "\n".join((b.get("code") or b.get("answer") or "") for b in B if b["k"] in ("ex", "exercise"))
    miss = [w for w in sorted(plain.KEYWORDS) if not re.search(r"(?<![\w])%s(?![\w])" % w, code)]
    miss += [f + "()" for f in sorted(plain.BUILTINS) if not re.search(r"(?<![\w])%s\(" % f, code)]
    nodesc = [f for f in sorted(plain.BUILTINS) if f not in FDESC]
    return miss, nodesc

# ------------------------------------------------------------------ inline text
def inline_tokens(t):
    """yield (text, style) where style in '', 'b', 'c', 'i'"""
    for m in re.finditer(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s][^*]*\*)|([^*`]+|[*`])", t):
        s = m.group(0)
        if m.group(1):
            yield (s[2:-2], "b") if s.startswith("**") else ((s[1:-1], "c") if s[0] == "`" else (s[1:-1], "i"))
        else: yield (s, "")

# ------------------------------------------------------------------ HTML
CSS = "body{font:17px/1.65 Georgia,serif;max-width:800px;margin:0 auto;padding:18px;color:#1f2937}h1{font-family:system-ui,sans-serif;color:#1d4ed8;border-bottom:3px solid #2563eb;padding-bottom:6px;margin-top:2.4em}h2{font-family:system-ui,sans-serif;color:#1e3a8a;margin-top:1.6em}.part{font:700 30px system-ui,sans-serif;color:#fff;background:#1d4ed8;padding:22px;border-radius:10px;margin-top:3em}pre{background:#f3f4f6;padding:10px;border-radius:6px;overflow-x:auto;font-size:14px;line-height:1.4}pre.out{background:#ecfdf5}code{background:#f3f4f6;padding:1px 5px;border-radius:4px;font-size:.92em}pre code{background:none;padding:0}.box{padding:10px 14px;border-left:5px solid;border-radius:6px;margin:14px 0;font-family:system-ui,sans-serif;font-size:15px}.tip{background:#eff6ff;border-color:#2563eb}.warn{background:#fffbeb;border-color:#d97706}.note{background:#f0fdf4;border-color:#16a34a}.ex{background:#faf5ff;border-color:#7c3aed}.label{font:700 12px system-ui,sans-serif;color:#6b7280;margin:8px 0 2px}table{border-collapse:collapse;display:block;overflow-x:auto;font:14px system-ui,sans-serif}td,th{border:1px solid #d1d5db;padding:5px 9px;text-align:left}th{background:#e5e7eb}@media(prefers-color-scheme:dark){body{background:#111827;color:#e5e7eb}pre,code{background:#1f2937}pre.out{background:#064e3b}.tip{background:#172554}.warn{background:#422006}.note{background:#052e16}.ex{background:#2e1065}td,th{border-color:#374151}th{background:#1f2937}}"
def h_inline(t): return "".join({"b": "<b>%s</b>", "c": "<code>%s</code>", "i": "<i>%s</i>", "": "%s"}[s] % html.escape(x) for x, s in inline_tokens(t))
def render_html(version, answers, glossary, errors):
    toc, body, nch = [], [], 0
    for b in B:
        k = b["k"]
        if k == "part": toc.append('<li><b>%s</b></li>' % html.escape(b["t"])); body.append('<div class="part">%s</div>%s' % (html.escape(b["t"]), "<p><i>%s</i></p>" % h_inline(b["lead"]) if b["lead"] else ""))
        elif k == "chapter": nch += 1; toc.append('<li><a href="#c%d">%s</a></li>' % (nch, html.escape(b["t"]))); body.append('<h1 id="c%d">Chapter %d. %s</h1>%s' % (nch, nch, html.escape(b["t"]), "<p><i>%s</i></p>" % h_inline(b["lead"]) if b["lead"] else ""))
        elif k == "h": body.append("<h2>%s</h2>" % html.escape(b["t"]))
        elif k == "p": body.append("<p>%s</p>" % h_inline(b["t"]))
        elif k == "bullets": body.append("<ul>%s</ul>" % "".join("<li>%s</li>" % h_inline(i) for i in b["items"]))
        elif k == "steps": body.append("<ol>%s</ol>" % "".join("<li>%s</li>" % h_inline(i) for i in b["items"]))
        elif k in ("tip", "warn", "note"): body.append('<div class="box %s"><b>%s</b> %s</div>' % (k, {"tip": "Tip.", "warn": "Careful.", "note": "Good to know."}[k], h_inline(b["t"])))
        elif k == "table": body.append("<table><tr>%s</tr>%s</table>" % ("".join("<th>%s</th>" % h_inline(c) for c in b["head"]), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % h_inline(c) for c in r) for r in b["rows"])))
        elif k == "ex":
            extra = ("<p class='label'>Fake model: its answers are not real.</p>" if b["ai"] else "") + ("<p class='label'>https://api.example.com stands for a real web service; this run used a small local test service.</p>" if b["net"] else "")
            body.append('%s<pre><code>%s</code></pre>%s<p class="label">What you see:</p><pre class="out"><code>%s</code></pre>' % ("<p class='label'>Type this:</p>", html.escape(b["code"]), extra, html.escape(b["out"])))
        elif k == "exercise": body.append('<div class="box ex"><b>Try it %s.</b> %s%s <i>(Answer at the back of the book.)</i></div>' % (b["num"], h_inline(b["q"]), (" <i>Hint: %s</i>" % h_inline(b["hint"])) if b["hint"] else ""))
    ans = "".join('<p><b>Try it %s.</b></p><pre><code>%s</code></pre><pre class="out"><code>%s</code></pre>' % (b["num"], html.escape(b["answer"]), html.escape(b["out"])) for b in answers)
    gl = "".join("<p><b>%s</b>: %s</p>" % (html.escape(t), h_inline(d)) for t, d in glossary)
    er = "".join("<p><b>%s</b><br>Why: %s<br>Fix: %s</p>" % (html.escape(m), h_inline(w), h_inline(f)) for m, w, f in errors)
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Plain Manual</title><style>%s</style></head><body><h1 style="margin-top:0;border:0;font-size:44px">The Plain Manual</h1><p><i>A friendly guide for complete beginners. Every example was run, and the output shown is real. Plain %s.</i></p><h2>Contents</h2><ol>%s</ol>%s<h1>Answers to the Try it boxes</h1>%s<h1>Glossary</h1>%s<h1>Error messages and what to do</h1>%s</body></html>' % (CSS, version, "".join(toc), "".join(body), ans, gl, er)

# ------------------------------------------------------------------ PDF (A4, made for printing)
def build_pdf(path, version, answers, glossary, errors, funcs):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak, Table, TableStyle, Preformatted, KeepTogether, NextPageTemplate, CondPageBreak
    from reportlab.platypus.tableofcontents import TableOfContents
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT, TA_CENTER
    fd = "/usr/share/fonts/truetype/dejavu/"
    for n, f in (("DV", "DejaVuSans.ttf"), ("DV-B", "DejaVuSans-Bold.ttf"), ("DV-I", "DejaVuSans-Oblique.ttf"), ("DV-BI", "DejaVuSans-BoldOblique.ttf"), ("DVM", "DejaVuSansMono.ttf"), ("DVM-B", "DejaVuSansMono-Bold.ttf")):
        pdfmetrics.registerFont(TTFont(n, fd + f))
    pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")
    NAVY, GREY = colors.HexColor("#1e3a8a"), colors.HexColor("#6b7280")
    st = dict(
        body=ParagraphStyle("body", fontName="DV", fontSize=10, leading=14.6, spaceAfter=6, alignment=TA_LEFT),
        lead=ParagraphStyle("lead", fontName="DV-I", fontSize=11, leading=16, textColor=GREY, spaceAfter=10),
        part=ParagraphStyle("Part", fontName="DV-B", fontSize=30, leading=36, textColor=NAVY, spaceBefore=90, spaceAfter=14),
        kick=ParagraphStyle("kick", fontName="DV-B", fontSize=10, textColor=GREY, spaceAfter=0),
        chap=ParagraphStyle("Chapter", fontName="DV-B", fontSize=21, leading=26, textColor=NAVY, spaceAfter=10),
        h2=ParagraphStyle("H2", fontName="DV-B", fontSize=13, leading=17, textColor=NAVY, spaceBefore=12, spaceAfter=5),
        label=ParagraphStyle("label", fontName="DV-B", fontSize=7.5, leading=9, textColor=GREY, spaceBefore=4, spaceAfter=1),
        code=ParagraphStyle("code", fontName="DVM", fontSize=8.3, leading=10.8),
        cell=ParagraphStyle("cell", fontName="DV", fontSize=8.8, leading=11.5),
        cellb=ParagraphStyle("cellb", fontName="DV-B", fontSize=8.8, leading=11.5),
        small=ParagraphStyle("small", fontName="DV", fontSize=8.5, leading=11.5, textColor=GREY),
        box=ParagraphStyle("box", fontName="DV", fontSize=9.3, leading=13.2))
    def mk(t):
        o = []
        for x, k in inline_tokens(t):
            x = x.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            o.append({"b": "<b>%s</b>", "c": '<font name="DVM" size="8.6" color="#7c2d12">%s</font>', "i": "<i>%s</i>", "": "%s"}[k] % x)
        return "".join(o)
    W = 170 * mm
    def wrap_lines(txt, width=86):
        out = []
        for ln in txt.split("\n"):
            ind = len(ln) - len(ln.lstrip())
            while len(ln) > width: out.append(ln[:width]); ln = " " * (ind + 2) + ln[width:]
            out.append(ln)
        return out
    def box(lines, bg, bar):
        res = []
        for i in range(0, max(len(lines), 1), 40):
            chunk = "\n".join(lines[i:i + 40]) or " "
            t = Table([[Preformatted(chunk, st["code"])]], colWidths=[W])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 3, bar), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
            res.append(t)
        return res
    def callout(label, text, bg, bar):
        t = Table([[Paragraph("<b>%s</b> %s" % (label, mk(text)), st["box"])]], colWidths=[W])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 4, bar), ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        return [Spacer(1, 4), t, Spacer(1, 8)]
    def code_out(code, out, ai=False, net=False, label="Type this:"):
        cl, ol = wrap_lines(code), wrap_lines(out)
        parts = [Paragraph(label, st["label"])] + box(cl, colors.HexColor("#f3f4f6"), colors.HexColor("#9ca3af"))
        if ai: parts.append(Paragraph("The AI model here is a FAKE one for practice. Its answers are not real.", st["small"]))
        if net: parts.append(Paragraph("https://api.example.com stands for a real web service. This run used a small local test service.", st["small"]))
        parts += [Paragraph("What you see:", st["label"])] + box(ol, colors.HexColor("#ecfdf5"), colors.HexColor("#16a34a")) + [Spacer(1, 6)]
        return [KeepTogether(parts)] if len(cl) + len(ol) <= 34 else parts
    def tbl(head, rows, widths=None):
        data = [[Paragraph("<b>%s</b>" % mk(c), st["cell"]) for c in head]] + [[Paragraph(mk(c), st["cell"]) for c in r] for r in rows]
        n = len(head); cw = [x * mm for x in widths] if widths else [W / n] * n
        t = Table(data, colWidths=cw, repeatRows=1)
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e5e7eb")), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9ca3af")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        return [t, Spacer(1, 8)]
    story, nch = [], 0
    class Doc(BaseDocTemplate):
        def afterFlowable(self, fl):
            if isinstance(fl, Paragraph) and fl.style.name in ("Part", "Chapter", "AppHead"):
                lvl = 0 if fl.style.name in ("Part", "AppHead") else 1
                txt = fl.getPlainText(); key = "k%d" % id(fl)
                self.canv.bookmarkPage(key); self.canv.addOutlineEntry(txt, key, lvl, 0); self.notify("TOCEntry", (lvl, txt, self.page, key))
    def draw_cover(c, d):
        c.saveState(); w, hgt = A4
        c.setFillColor(NAVY); c.rect(0, hgt - 95 * mm, w, 95 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white); c.setFont("DV-B", 44); c.drawString(25 * mm, hgt - 52 * mm, "The Plain Manual")
        c.setFont("DV", 15); c.drawString(25 * mm, hgt - 66 * mm, "A friendly guide for complete beginners")
        c.setFillColor(NAVY); c.setFont("DV-B", 13); c.drawString(25 * mm, hgt - 125 * mm, "Clean data, make reports, check numbers,")
        c.drawString(25 * mm, hgt - 133 * mm, "connect systems and use AI safely,")
        c.drawString(25 * mm, hgt - 141 * mm, "with simple commands that read like English.")
        c.setFillColor(GREY); c.setFont("DV", 10); c.drawString(25 * mm, 30 * mm, "Plain version %s  |  %s" % (version, datetime.date.today().strftime("%B %Y"))); c.drawString(25 * mm, 24 * mm, "Every example in this book was run; the output shown is real.")
        c.restoreState()
    def draw_page(c, d):
        c.saveState(); c.setFont("DV", 8); c.setFillColor(GREY)
        c.drawString(22 * mm, 12 * mm, "The Plain Manual"); c.drawRightString(A4[0] - 18 * mm, 12 * mm, "%d" % d.page)
        c.setStrokeColor(colors.HexColor("#d1d5db")); c.line(22 * mm, 16 * mm, A4[0] - 18 * mm, 16 * mm); c.restoreState()
    doc = Doc(path, pagesize=A4, leftMargin=22 * mm, rightMargin=18 * mm, topMargin=20 * mm, bottomMargin=22 * mm, title="The Plain Manual", author="Plain", subject="A friendly guide for complete beginners")
    fr = Frame(22 * mm, 22 * mm, W, A4[1] - 42 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="cover", frames=[Frame(0, 0, 1, 1)], onPage=draw_cover), PageTemplate(id="body", frames=[fr], onPage=draw_page)])
    toc = TableOfContents(); toc.levelStyles = [ParagraphStyle("t0", fontName="DV-B", fontSize=10.5, leading=17, spaceBefore=6, textColor=NAVY), ParagraphStyle("t1", fontName="DV", fontSize=9.5, leading=14, leftIndent=14)]
    story += [NextPageTemplate("body"), PageBreak(), Paragraph("Contents", st["chap"]), toc]
    for b in B:
        k = b["k"]
        if k == "part": story += [PageBreak(), Paragraph(mk(b["t"]), st["part"])] + ([Paragraph(mk(b["lead"]), st["lead"])] if b["lead"] else [])
        elif k == "chapter":
            nch += 1; story += [PageBreak(), Paragraph("CHAPTER %d" % nch, st["kick"]), Paragraph(mk(b["t"]), st["chap"])] + ([Paragraph(mk(b["lead"]), st["lead"])] if b["lead"] else [])
        elif k == "h": story += [CondPageBreak(45 * mm), Paragraph(mk(b["t"]), st["h2"])]
        elif k == "p": story.append(Paragraph(mk(b["t"]), st["body"]))
        elif k in ("bullets", "steps"):
            for i, it in enumerate(b["items"], 1): story.append(Paragraph(mk(it), ParagraphStyle("li", parent=st["body"], leftIndent=16, bulletIndent=3, spaceAfter=3), bulletText="\u2022" if k == "bullets" else "%d." % i))
            story.append(Spacer(1, 4))
        elif k == "tip": story += callout("Tip.", b["t"], colors.HexColor("#eff6ff"), colors.HexColor("#2563eb"))
        elif k == "warn": story += callout("Careful.", b["t"], colors.HexColor("#fffbeb"), colors.HexColor("#d97706"))
        elif k == "note": story += callout("Good to know.", b["t"], colors.HexColor("#f0fdf4"), colors.HexColor("#16a34a"))
        elif k == "table": story += tbl(b["head"], b["rows"], b["widths"])
        elif k == "ex": story += code_out(b["code"], b["out"], b["ai"], b["net"])
        elif k == "exercise": story += callout("Try it %s." % b["num"], b["q"] + ((" Hint: " + b["hint"]) if b["hint"] else "") + "  (Answer at the back of the book.)", colors.HexColor("#faf5ff"), colors.HexColor("#7c3aed"))
    story += [PageBreak(), Paragraph("Answers to the Try it boxes", st["part"] if False else ParagraphStyle("AppHead", parent=st["chap"])), Paragraph("Your answer may look different and still be right. Check that the output matches.", st["lead"])]
    for b in answers: story += [CondPageBreak(40 * mm), Paragraph("<b>Try it %s</b>" % b["num"], st["body"])] + code_out(b["answer"], b["out"], b.get("ai"), b.get("net"), "One answer:")
    story += [PageBreak(), Paragraph("Error messages and what to do", ParagraphStyle("AppHead", parent=st["chap"])), Paragraph("Plain explains problems in words and shows the line. These are the ones you will meet most.", st["lead"])]
    for b in errors: story += [KeepTogether([Paragraph("<b>%s</b>" % mk(b["msg"]).replace("\n", " "), st["body"]), Paragraph("<b>Why:</b> %s" % mk(b["why"]), st["small"]), Paragraph("<b>Fix:</b> %s" % mk(b["fix"]), st["small"]), Spacer(1, 6)])]
    story += [PageBreak(), Paragraph("Glossary", ParagraphStyle("AppHead", parent=st["chap"]))] + [Paragraph("<b>%s</b>. %s" % (mk(t), mk(d)), st["body"]) for t, d in glossary]
    story += [PageBreak(), Paragraph("Quick reference: every function", ParagraphStyle("AppHead", parent=st["chap"])), Paragraph("Use a function like this: `name(value, value)`. Round brackets are required.", st["lead"])] + tbl(["Function", "What it does"], [["`%s`" % n, d] for n, d in funcs], [42, 128])
    doc.multiBuild(story)

def main():
    load(); bad = execute(); miss, nodesc = coverage()
    ex_n = sum(1 for b in B if b["k"] in ("ex", "exercise", "err"))
    for n, e in bad: print("BROKEN:", n, "->", e)
    if miss: print("NOT COVERED:", ", ".join(miss))
    if nodesc: print("NO DESCRIPTION:", ", ".join(nodesc))
    print("%d runnable examples, %d broken, %d not covered, %d without description" % (ex_n, len(bad), len(miss), len(nodesc)))
    if bad or miss or nodesc or "--check" in sys.argv: return 1 if (bad or miss or nodesc) else 0
    answers = [b for b in B if b["k"] == "exercise"]; glossary = sorted(((b["t"], b["d"]) for b in B if b["k"] == "term"), key=lambda x: x[0].lower())
    errors = [dict(msg=b["msg"], why=b["why"], fix=b["fix"]) for b in B if b["k"] == "err"]; funcs = sorted(FDESC.items())
    v = plain.__version__
    build_pdf(os.path.join(ROOT, "Plain-Manual.pdf"), v, answers, glossary, errors, funcs)
    open(os.path.join(ROOT, "Plain-Manual.html"), "w", encoding="utf-8").write(render_html(v, answers, glossary, [(e["msg"], e["why"], e["fix"]) for e in errors]))
    print("written Plain-Manual.pdf and Plain-Manual.html"); return 0

if __name__ == "__main__": sys.exit(main())
