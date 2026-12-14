"""Writes docs/view/index.html, the page that opens shared plans. Run after changing report.py's CSS or tools/viewer.js."""
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "skills" / "boothwise" / "scripts"))
import report  # noqa: E402

js = (root / "tools" / "viewer.js").read_text(encoding="utf-8")
csp = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; "
       "base-uri 'none'; form-action 'none'; connect-src 'none'")
page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{csp}"><meta name="referrer" content="no-referrer"><meta name="robots" content="noindex">
<title>Boothwise shared plan</title><link rel="icon" href="{report.FAVICON}"><style>{report.CSS}
.shared{{background:var(--soft);border-radius:14px;padding:12px 16px;font-size:.9rem;color:var(--mute);margin:0 0 16px}}main>section.hero{{margin-top:0}}</style></head>
<body id="top"><div class="top"><div class="row"><a class="logo" href="https://github.com/radwahamada1/boothwise" target="_blank" rel="noopener">{report.LOGO}{report.NAME}</a></div></div>
<div id="app"><main><p class="sub">Opening the plan…</p></main></div><script>{js}</script></body></html>'''
(root / "docs" / "view").mkdir(parents=True, exist_ok=True)
(root / "docs" / "view" / "index.html").write_text(page, encoding="utf-8", newline="\n")
print(root / "docs" / "view" / "index.html", len(page))
