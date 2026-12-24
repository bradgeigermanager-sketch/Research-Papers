import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
assert catalog["schema_version"] == "1.0.0"
entries = catalog["entries"]
paths = [item["path"] for item in entries]
assert len(paths) == len(set(paths)), "Duplicate catalogue paths"
assert catalog["counts"]["total"] == len(entries)
assert catalog["counts"]["pdf"] == sum(item["kind"] == "pdf" for item in entries)
assert catalog["counts"]["text"] == sum(item["kind"] == "text" for item in entries)
assert catalog["counts"]["other"] == sum(item["kind"] == "file" for item in entries)
for item in entries:
    assert re.fullmatch(r"[0-9a-f]{40}", item["git_blob_sha"]), item["path"]
    assert (ROOT / item["path"]).is_file(), f"Missing source file: {item['path']}"
    assert item["kind"] in {"pdf", "text", "file"}, item["path"]

class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.has_main = False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, f"Duplicate HTML id: {attrs['id']}"
            self.ids.add(attrs["id"])
        if tag == "main":
            self.has_main = True

page = (ROOT / "index.html").read_text(encoding="utf-8")
parser = DocumentParser()
parser.feed(page)
assert parser.has_main, "Missing main landmark"
for required in ("catalog.json", "aria-label", "Skip to document catalogue", "PDF"):
    assert required.lower() in page.lower(), f"Missing expected page feature: {required}"
print(f"Validated {len(entries)} catalogue records: {catalog['counts']['pdf']} PDFs, {catalog['counts']['text']} text/source files, {catalog['counts']['other']} other files.")
