"""Writes docs/guide/index.html, the public job fair playbook, from tools/guide.src.html and report.py's styles."""
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "skills" / "boothwise" / "scripts"))
import report  # noqa: E402

page = (root / "tools" / "guide.src.html").read_text(encoding="utf-8")
page = page.replace("{{CSS}}", report.CSS).replace("{{LOGO}}", report.LOGO).replace("{{FAVICON}}", report.FAVICON)
out = root / "docs" / "guide" / "index.html"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(page, encoding="utf-8", newline="\n")
print(out, len(page))
