import marimo

app = marimo.App(width="full", app_title="Ars Verbi site notebook")


@app.cell
def _():
    import csv, glob, html, io, os, re
    from collections import Counter, defaultdict
    from datetime import datetime
    import marimo as mo
    return Counter, csv, datetime, defaultdict, glob, html, io, mo, os, re


@app.cell
def _(mo):
    mo.md("""
    # Ars Verbi site notebook
    Reads the built site in `public/` and the Ask Appleyard log. It never changes either.
    Rebuild the site (or `git pull`) to refresh the page figures; run `python export_log.py` to refresh the log.
    """)
    return


@app.cell
def _(defaultdict, glob, html, os, re):
    # ---- read every built page once ----
    PUB = "public"
    files = sorted(glob.glob(os.path.join(PUB, "*.html")))
    names = {os.path.basename(_f) for _f in files}
    pages, inbound, broken = {}, defaultdict(set), []
    for _f in files:
        _n = os.path.basename(_f)
        _h = open(_f, encoding="utf-8").read()
        _m = re.search(r"<title>(.*?)</title>", _h, re.S)
        _main = re.search(r'<_main class="content".*?</_main>', _h, re.S)
        _main = _main.group(0) if _main else _h
        _text = re.sub(r"<(script|style)\b.*?</\1>|<[^>]+>", " ", _main, flags=re.S)
        for _href in re.findall(r'<a [^>]*?_href="([^"#?]+)', _main):
            if re.match(r"(https?:|mailto:|tel:|javascript:)", _href): continue
            _tgt = os.path.basename(_href)
            if _tgt.endswith(".html"):
                if _tgt in names:
                    if _tgt != _n: inbound[_tgt].add(_n)
                else:
                    broken.append({"page": _n, "link": _href})
        pages[_n] = {
            "page": _n,
            "title": re.sub(r"\s+", " ", html.unescape(_m.group(1))).split(" | ")[0].strip() if _m else _n,
            "words": len(_text.split()),
            "images": _main.count("<img"),
            "quizzes/tools": _main.count("<button"),
        }
    # part label from the part-NN-* page title; pNN-* pages belong to it
    part_title = {re.match(r"part-(\d+)", _n).group(1): _p["title"] for _n, _p in pages.items() if _n.startswith("part-")}
    for _n, _p in pages.items():
        _k = re.match(r"p(\d\d)-", _n)
        _p["part"] = ("%s. %s" % (_k.group(1), part_title.get(_k.group(1), "")) if _k else
                     ("%s. %s" % (re.match(r"part-(\d+)", _n).group(1), part_title[re.match(r"part-(\d+)", _n).group(1)]) if _n.startswith("part-")
                      else "Tools and other pages"))
        _p["inbound links"] = len(inbound.get(_n, ()))
    rows = list(pages.values())
    return broken, inbound, pages, rows


@app.cell
def _(mo, rows):
    def _stat(label, value):
        return mo.md(f"<div style='padding:.6rem 1rem;border:1px solid #e6e1d8;border-radius:8px'>"
                     f"<div style='font-size:1.6rem;font-weight:700'>{value}</div><div style='color:#666'>{label}</div></div>")
    _thin = sum(r["words"] < 300 for r in rows)
    _total = sum(r["words"] for r in rows)
    cards = mo.hstack([_stat("pages", len(rows)), _stat("words", f"{_total:,}"), _stat("images", sum(r['images'] for r in rows)),
                       _stat("pages under 300 words", _thin), _stat("reading time (hours)", round(_total / 230 / 60, 1))],
                      justify="start", gap=1)
    return (cards,)


@app.cell
def _(defaultdict, mo, rows):
    # words per part as plain CSS bars (no chart library needed)
    _by = defaultdict(lambda: [0, 0])
    for _r in rows:
        _by[_r["part"]][0] += 1; _by[_r["part"]][1] += _r["words"]
    _top = max(v[1] for v in _by.values())
    _bars = "".join(
        f"<tr><td style='padding:2px 10px 2px 0'>{k}</td><td style='width:100%'>"
        f"<div style='background:#7a1f2b;height:14px;width:{100 * w / _top:.1f}%;min-width:2px'></div></td>"
        f"<td style='padding-left:10px;white-space:nowrap;color:#666'>{n} pages, {w:,} words</td></tr>"
        for k, (n, w) in sorted(_by.items()))
    parts_chart = mo.md(f"<table style='width:100%;border-collapse:collapse'>{_bars}</table>")
    return (parts_chart,)


@app.cell
def _(mo, rows):
    q = mo.ui.text(placeholder="Search title or file name", label="Find", full_width=True)
    part = mo.ui.dropdown(["All parts"] + sorted({r["part"] for r in rows}), value="All parts", label="Part")
    maxw = mo.ui.slider(0, 3000, value=0, step=50, label="At most this many words (0 = no limit)", full_width=True)
    return maxw, part, q


@app.cell
def _(maxw, mo, part, q, rows):
    shown = [r for r in rows if q.value.lower() in (r["page"] + r["title"]).lower()
             and (part.value == "All parts" or r["part"] == part.value)
             and (maxw.value == 0 or r["words"] <= maxw.value)]
    pages_tab = mo.vstack([
        mo.hstack([q, part], widths=[2, 1]), maxw,
        mo.md(f"**{len(shown)}** of {len(rows)} pages. Select rows to see them in the box below."),
        mo.ui.table(shown, selection="multi", page_size=15, pagination=True),
    ])
    return (pages_tab,)


@app.cell
def _(broken, inbound, mo, pages):
    # pages nothing in the main text links to (the sidebar and search still reach them)
    lonely = sorted(n for n in pages if not inbound.get(n) and not n.startswith("part-") and n not in ("index.html", "404.html"))
    links_tab = mo.vstack([
        mo.md(f"### Broken internal links: {len(broken)}\nA link in the main text to a page that does not exist in `public/`."),
        mo.ui.table(broken, selection=None) if broken else mo.md("None found."),
        mo.md(f"### Pages no other page links to: {len(lonely)}\n"
              "Students reach these only through the sidebar or search. Consider linking them from a related page."),
        mo.ui.table([{"page": n, "title": pages[n]["title"], "words": pages[n]["words"]} for n in lonely], selection=None, page_size=10),
    ])
    return (links_tab,)


@app.cell
def _(mo):
    up = mo.ui.file(filetypes=[".csv"], label="Choose a different question log (optional)")
    return (up,)


@app.cell
def _(csv, io, os, up):
    # the log holds IP addresses: drop them straight away
    raw = up.contents().decode("utf-8-sig") if up.value else (
        open("question-log.csv", encoding="utf-8-sig").read() if os.path.exists("question-log.csv") else "")
    log = [{k: v for k, v in r.items() if k != "ip"} for r in csv.DictReader(io.StringIO(raw))]
    return (log,)


@app.cell
def _(Counter, defaultdict, datetime, log, mo, re, up):
    if not log:
        students_tab = mo.vstack([up, mo.md("No log loaded. Run `python export_log.py` in this folder, then reload.")])
    else:
        _gaps = [{"time": _r["time (UTC)"][:16].replace("T", " "), "question": _r["question"]} for _r in log if _r["flag"]]
        _stop = set("what is the a an of in to and how do does i my for on it that this with about can you are why be as at by from "
                   "me should would could there their they them which when who whom was were have has had not but or if so".split())
        _words = Counter(w for _r in log for w in re.findall(r"[a-z']{3,}", _r["question"].lower()) if w not in _stop)
        _weeks = defaultdict(int)
        for _r in log:
            try:
                _d = datetime.fromisoformat(_r["time (UTC)"].replace("Z", "+00:00"))
                _weeks["%d-W%02d" % _d.isocalendar()[:2]] += 1
            except ValueError: pass
        _mx = max(_weeks.values(), default=1)
        _wk = "".join(f"<tr><td style='padding-right:10px'>{k}</td><td style='width:100%'><div style='background:#b7892f;height:12px;"
                     f"width:{100 * v / _mx:.1f}%;min-width:2px'></div></td><td style='padding-left:10px'>{v}</td></tr>"
                     for k, v in sorted(_weeks.items()))
        # wellbeing entries are never listed here: read them in the CSV from export_log.py
        _n_care = sum(1 for _r in log if _r["concern"])
        students_tab = mo.vstack([
            up,
            mo.md(f"**{len(log)}** questions; **{len(_gaps)}** the guide did not cover."),
            mo.callout(mo.md(f"**{_n_care}** entries are marked for wellbeing follow-up (HIGH or check). "
                             "They are not shown here: open `question-log.csv` and read them in full."),
                       kind="warn" if _n_care else "success"),
            mo.md("### Questions per week"), mo.md(f"<table style='width:100%'>{_wk}</table>"),
            mo.md("### Not covered: write these next"),
            mo.ui.table(_gaps, selection=None, page_size=10),
            mo.md("### Most common words"),
            mo.ui.table([{"word": w, "count": c} for w, c in _words.most_common(40)], selection=None, page_size=10),
        ])
    return (students_tab,)


@app.cell
def _(csv, io, mo):
    gc = mo.ui.file(filetypes=[".csv"], label="GoatCounter export (Events or Pages, CSV)")
    return (gc,)


@app.cell
def _(csv, gc, io, mo):
    # GoatCounter: Dashboard > Export CSV. Search events are paths like search-no-results/<words>.
    if not gc.value:
        search_tab = mo.vstack([gc, mo.md("In GoatCounter choose **Settings > Export**, download the CSV and drop it here. "
                                          "Searches that found nothing (`search-no-results/...`) become your reading list.")])
    else:
        _rd = list(csv.DictReader(io.StringIO(gc.contents().decode("utf-8-sig"))))
        _pathk = next((k for k in _rd[0] if k.lower().lstrip("0123456789, ").startswith("path") or "path" in k.lower()), None) if _rd else None
        _miss = {}
        for _r in _rd if _pathk else []:
            _p = _r[_pathk]
            if "search-no-results/" in _p:
                _w = _p.split("search-no-results/", 1)[1].replace("+", " ").lower()
                _miss[_w] = _miss.get(_w, 0) + 1
        search_tab = mo.vstack([gc, mo.md(f"**{sum(_miss.values())}** searches found nothing, across **{len(_miss)}** different phrases:"),
                                mo.ui.table([{"search": k, "times": v} for k, v in sorted(_miss.items(), key=lambda x: -x[1])],
                                            selection=None, page_size=15)])
    return (search_tab,)


@app.cell
def _(cards, links_tab, mo, pages_tab, parts_chart, search_tab, students_tab):
    mo.ui.tabs({
        "Overview": mo.vstack([cards, mo.md("### Words in each part"), parts_chart]),
        "Pages": pages_tab,
        "Link health": links_tab,
        "What students ask": students_tab,
        "Searches that found nothing": search_tab,
    })
    return


if __name__ == "__main__":
    app.run()
