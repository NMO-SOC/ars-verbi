"""public/ must hold the current style.css and site.js (build.py copies them; a build that wasn't committed leaves stale copies)."""
import filecmp, sys
bad = [f for f in ("style.css", "site.js", "sw.js") if not filecmp.cmp(f, "public/" + ("assets/" if f != "sw.js" else "") + f, shallow=False)]
if bad: sys.exit("public/ is out of date for: " + ", ".join(bad) + " - run build.py and commit public/")
print("public sync ok")
