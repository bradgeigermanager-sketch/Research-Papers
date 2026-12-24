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
    # GitHub Actions runners use filesystems with a 255-byte filename limit.
    # Preserve over-limit repository paths in the catalogue; the reader falls
    # back to the raw GitHub source for those files.
    filename = item["path"].rsplit("/", 1)[-1]
    if len(filename.encode("utf-8")) <= 255:
        assert (ROOT / item["path"]).is_file(), f"Missing source file: {item['path']}"
    assert item["kind"] in {"pdf", "text", "file"}, item["path"]

# The enrichment queue must cover the catalogue exactly without asserting
# unreviewed bibliographic or subject metadata.
queue = json.loads((ROOT / "metadata/review-queue.json").read_text(encoding="utf-8"))
schema = json.loads((ROOT / "schemas/document-metadata.schema.json").read_text(encoding="utf-8"))
assert queue["schema_version"] == "1.0.0"
assert queue["generated_from_catalog_revision"] == catalog["source_revision"]
assert schema["$schema"].endswith("2020-12/schema")
records = queue["entries"]
queue_paths = [item["document_id"] for item in records]
assert len(queue_paths) == len(set(queue_paths)), "Duplicate metadata queue document IDs"
assert set(queue_paths) == set(paths), "Metadata queue and catalogue paths differ"
catalog_by_path = {item["path"]: item for item in entries}
for record in records:
    source = catalog_by_path[record["document_id"]]
    assert record["source_path"] == source["path"]
    assert record["source_git_blob_sha"] == source["git_blob_sha"]
    assert record["source_revision"] == catalog["source_revision"]
    assert record["review_status"] in {"unreviewed", "in_review", "reviewed", "needs_source"}
    assert isinstance(record["metadata"]["subjects"], list)
    if record["review_status"] == "unreviewed":
        assert record["metadata"]["subjects"] == [], record["document_id"]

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
for required in ("catalog.json", "aria-label", "Skip to document browser", "PDF", "data-view", "renderMarkdown", "renderBib", "data-lines", "data-wrap"):
    assert required.lower() in page.lower(), f"Missing expected page feature: {required}"

print(
    f"Validated {len(entries)} catalogue records and {len(records)} metadata queue records: "
    f"{catalog['counts']['pdf']} PDFs, {catalog['counts']['text']} text/source files, "
    f"{catalog['counts']['other']} other files."
)
