"""Generate a small report and retarget a web link to its local definition."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pymupdf as pdf

folder = Path("demo")
folder.mkdir(exist_ok=True)
source = folder / "source.pdf"
plan = folder / "links.json"
output = folder / "linked.pdf"
if any(path.exists() for path in (source, plan, output)):
    raise SystemExit("Choose a fresh working directory for the demo.")
with pdf.open() as doc:
    doc.new_page().insert_text((72, 90), "See REQ-001 for the export requirement.")
    doc.new_page().insert_text((72, 130), "REQ-001  Include all figures in the PDF.")
    page = doc[0]
    page.insert_link({"kind": pdf.LINK_URI, "from": page.search_for("REQ-001")[0],
                      "uri": "https://example.org/requirements"})
    doc.save(source)
with pdf.open(source) as doc:
    link = doc[0].get_links()[0]
    target = doc[1].search_for("REQ-001")[0]
plan.write_text(json.dumps({
    "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "links": [{"page": 1, "replace_xref": link["xref"], "target_page": 2,
               "target_y": target.y0 - 15}]
}, indent=2))
checker = Path(__file__).resolve().parents[1] / "scripts" / "pdf_check.py"
subprocess.run([sys.executable, checker, "patch", source, plan, output], check=True)
