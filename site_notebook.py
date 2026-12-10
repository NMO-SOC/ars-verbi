import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import csv, glob, io, os, re
    from collections import Counter
    import marimo as mo
    return Counter, csv, glob, io, mo, os, re


@app.cell
def _(mo):
    mo.md("""
    # Ars Verbi site notebook
    Run with `marimo edit site_notebook.py`. Two views: **what the site holds** (read from `public/`)
    and **what students ask** (from `python export_log.py`; the log holds IP addresses, so they are dropped here).
    """)
    return


@app.cell
def _(glob, os, re):
    pages = []
    for f in sorted(glob.glob(os.path.join("public", "*.html"))):
        h = open(f, encoding="utf-8").read()
        t = re.search(r"<title>(.*?)</title>", h, re.S)
        body = re.sub(r"<(script|style)\b.*?</\1>|<[^>]+>", " ", h, flags=re.S)
        pages.append({
            "page": os.path.basename(f),
            "title": re.sub(r"\s+", " ", t.group(1)).strip() if t else "",
            "words": len(body.split()),
            "images": h.count("<img"),
            "links": len(re.findall(r'<a [^>]*href="', h)),
        })
    return (pages,)


@app.cell
def _(mo, pages):
    q = mo.ui.text(label="Page title or file contains")
    short = mo.ui.slider(0, 3000, value=0, step=50, label="Show pages with at most this many words (0 = all)")
    mo.vstack([mo.md(f"## Pages ({len(pages)})"), q, short])
    return q, short


@app.cell
def _(mo, pages, q, short):
    rows = [p for p in pages
            if q.value.lower() in (p["page"] + p["title"]).lower()
            and (short.value == 0 or p["words"] <= short.value)]
    mo.vstack([mo.md(f"{len(rows)} shown. Thin pages are candidates to expand or merge."), mo.ui.table(rows, selection=None)])
    return


@app.cell
def _(mo):
    up = mo.ui.file(filetypes=[".csv"], label="question-log.csv (optional; defaults to the file in this folder)")
    mo.vstack([mo.md("## What students ask Mrs Appleyard"), up])
    return (up,)


@app.cell
def _(csv, io, os, up):
    raw = up.contents().decode("utf-8-sig") if up.value else (
        open("question-log.csv", encoding="utf-8-sig").read() if os.path.exists("question-log.csv") else "")
    log = [{k: v for k, v in r.items() if k != "ip"} for r in csv.DictReader(io.StringIO(raw))]
    return (log,)


@app.cell
def _(Counter, log, mo, re):
    if not log:
        out = mo.md("No log loaded. Run `python export_log.py`, then reload.")
    else:
        flagged = [{"time": r["time (UTC)"], "question": r["question"]} for r in log if r["flag"]]
        stop = set("what is the a an of in to and how do does i my for on it that this with about can you are why be as at by from".split())
        words = Counter(w for r in log for w in re.findall(r"[a-z']{3,}", r["question"].lower()) if w not in stop)
        out = mo.vstack([
            mo.md(f"{len(log)} questions, **{len(flagged)}** where the guide did not cover it (write these next):"),
            mo.ui.table(flagged, selection=None),
            mo.md("Most common words in questions:"),
            mo.ui.table([{"word": w, "count": c} for w, c in words.most_common(30)], selection=None),
        ])
    out
    return


if __name__ == "__main__":
    app.run()
