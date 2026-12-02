"""Build the public web page docs/index.html from the published data files.

Usage (from the repository root):
    python3 scripts/build_site.py
Reads data/inventory.json and data/validation.json and the page template
site_src/template.html; the page shows only figures from these files.
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
inv = json.load(open(os.path.join(ROOT, "data", "inventory.json"), encoding="utf-8"))
val = json.load(open(os.path.join(ROOT, "data", "validation.json"), encoding="utf-8"))
assert val["failed"] == 0, "Validation failed: the page is not built"
inv["validation"] = {"total": val["total"], "passed": val["passed"]}
page = {k: inv[k] for k in ["meta", "totals", "scope1", "scope3", "equity_share", "herd", "drivers", "countries", "validation"]}
page["purchases"] = inv["purchases"][:20]
tpl = open(os.path.join(ROOT, "site_src", "template.html"), encoding="utf-8").read()
data = json.dumps(page, separators=(",", ":"), default=str).replace("</", "<\\/")
os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
open(os.path.join(ROOT, "docs", "index.html"), "w", encoding="utf-8").write(tpl.replace("__DATA__", data))
open(os.path.join(ROOT, "docs", ".nojekyll"), "w").close()
print("docs/index.html written,", len(data), "bytes of data")
