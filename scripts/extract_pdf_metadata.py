#!/usr/bin/env python3
"""Extract page-addressable PDF text and raw metadata as unverified candidates.

The script never edits source files or promotes extracted values to verified
bibliographic metadata. Generated output should remain a build artifact.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_pdf(path: Path, source_revision: str) -> dict:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("PDF extraction requires pypdf; install it with 'python -m pip install pypdf'.") from exc

    record = {
        "source_path": path.relative_to(ROOT).as_posix(),
        "source_revision": source_revision,
        "source_sha256": sha256_file(path),
        "extraction_method": "pypdf_page_text",
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "metadata_status": "extracted_unverified",
        "raw_pdf_metadata": {},
        "page_count": 0,
        "pages": [],
        "warnings": [],
    }
    try:
        reader = PdfReader(str(path), strict=False)
        record["page_count"] = len(reader.pages)
        if reader.is_encrypted:
            try:
                unlocked = reader.decrypt("")
            except Exception:
                unlocked = 0
            if not unlocked:
                record["warnings"].append("encrypted_pdf_not_readable_without_password")
                record["extraction_status"] = "encrypted"
                return record
        metadata = reader.metadata
        if metadata:
            for key, value in metadata.items():
                record["raw_pdf_metadata"][str(key)] = str(value) if value is not None else None
        for page_number, page in enumerate(reader.pages, start=1):
            try:
                text = page.extract_text() or ""
                record["pages"].append({
                    "page": page_number,
                    "text": text,
                    "character_count": len(text),
                    "extraction_status": "text_extracted" if text.strip() else "no_text_detected",
                })
            except Exception as exc:  # keep the page-level failure visible
                record["pages"].append({
                    "page": page_number,
                    "text": "",
                    "character_count": 0,
                    "extraction_status": "page_extraction_error",
                    "error_type": type(exc).__name__,
                })
                record["warnings"].append(f"page_{page_number}_extraction_error")
        nonempty = sum(bool(item["text"].strip()) for item in record["pages"])
        record["extraction_status"] = "complete" if record["pages"] and nonempty == len(record["pages"]) else (
            "partial" if nonempty else "no_text_detected"
        )
        if record["extraction_status"] != "complete":
            record["warnings"].append("some_pages_have_no_extractable_text_or_failed")
        return record
    except Exception as exc:
        record["extraction_status"] = "document_extraction_error"
        record["warnings"].append(f"document_error:{type(exc).__name__}")
        return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("build/pdf-extraction-candidates.jsonl"))
    parser.add_argument("--limit", type=int, default=0, help="Optional maximum number of PDFs (0 means all).")
    parser.add_argument("--check-only", action="store_true", help="Check catalogue inputs and dependency without writing output.")
    args = parser.parse_args()

    catalog_path = ROOT / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    pdfs = [item for item in catalog["entries"] if item["kind"] == "pdf"]
    if args.limit < 0:
        parser.error("--limit must be zero or greater")
    if args.limit:
        pdfs = pdfs[:args.limit]
    missing = [item["path"] for item in pdfs if not (ROOT / item["path"]).is_file()]
    if missing:
        print("Missing PDF source(s): " + ", ".join(missing), file=sys.stderr)
        return 2
    try:
        from pypdf import PdfReader  # noqa: F401
    except ImportError:
        print("Missing dependency: pypdf. Install with 'python -m pip install pypdf'.", file=sys.stderr)
        return 2

    if args.check_only:
        print(f"PDF extraction ready: {len(pdfs)} catalogue PDFs; no files written.")
        return 0

    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    failures = 0
    with output.open("w", encoding="utf-8") as handle:
        for item in pdfs:
            result = extract_pdf(ROOT / item["path"], catalog["source_revision"])
            if result.get("extraction_status") in {"document_extraction_error", "encrypted"}:
                failures += 1
            handle.write(json.dumps(result, ensure_ascii=False) + "\\n")
    print(f"Wrote {len(pdfs)} PDF candidate records to {output.relative_to(ROOT) if output.is_relative_to(ROOT) else output}; {failures} require attention.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
