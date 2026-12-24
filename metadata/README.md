# Document metadata and review queue

This directory adds a controlled enrichment layer over the immutable source-file catalogue. It does not modify, rename, or replace source documents.

## Files

- `review-queue.json`: one review candidate for each catalogue entry, initialized as `unreviewed`.
- `document-metadata.schema.json`: JSON Schema for each metadata record.
- `README.md`: workflow and editorial rules.

## Identity and source integrity

- `document_id` is initially the exact repository path. A path change requires an explicit identity migration record; do not silently treat a rename as a new document or silently redirect an old ID.
- `source_path`, `source_git_blob_sha`, and `source_revision` identify the source snapshot used for review.
- When the source blob changes, mark affected metadata stale and re-review fields that depend on document content.
- Keep the file catalogue as the source of truth for file inventory and Git provenance.

## Field-level evidence

Each populated field must have a corresponding `field_provenance` entry. Record:
- where the value came from (source path and, where relevant, page);
- how it was obtained (front matter, body, embedded metadata, external registry, or human verification);
- whether it is merely extracted, externally matched, human verified, conflicting, or not found.

Do not promote extracted metadata to verified metadata automatically. Preserve conflicting values and record the conflict instead of selecting one without explanation.

## Subject classification

Use a controlled vocabulary, not filename keyword matching alone. Each subject assignment must be supported by content evidence and carry a provenance entry. Distinguish:
- primary subject: the document's central subject;
- secondary subject: a substantial supporting topic;
- incidental mention: do not promote to a subject label.

The current schema's `subjects` array is intentionally empty for all unreviewed records. Future vocabulary terms should have stable IDs, preferred labels, definitions, broader/narrower relationships, and aliases.

## Relationships

A relationship is not established by similar filenames. Use the enumerated relationship types and set evidence status to `proposed`, `source_supported`, or `human_verified`. For citations, verify the reference in the source. For versions/translations, compare document contents and record the evidence.

## Review sequence

1. Confirm the source path and blob identifier still match the current catalogue.
2. Inspect the document itself; for PDFs, retain page references.
3. Extract candidate title, authors, date, abstract, DOI, language, and references where present.
4. Validate external identifiers against authoritative registries when applicable.
5. Record each field's provenance and review status.
6. Assign controlled subjects only after content review.
7. Add relationships only with explicit evidence.
8. Update the queue and run validation.

## Status meanings

- `unreviewed`: no content-level review has been recorded.
- `in_review`: active review is underway.
- `reviewed`: the record's populated fields have been checked against evidence.
- `needs_source`: source is unavailable or insufficient for the intended field.

A document marked `reviewed` is not thereby peer-reviewed, published, scientifically validated, or legally authoritative. These are separate attributes and require their own evidence.


## PDF extraction pipeline

`scripts/extract_pdf_metadata.py` creates a page-addressable extraction artifact from the catalogue's PDF entries. It records the source path, catalogue revision, SHA-256 of the exact PDF bytes, extraction timestamp/method, raw embedded PDF metadata, page count, per-page text, and extraction warnings/status.

Run locally from a checkout:

```bash
python -m pip install pypdf
python scripts/extract_pdf_metadata.py --check-only
python scripts/extract_pdf_metadata.py
```

The default output is `build/pdf-extraction-candidates.jsonl`. It is a generated working artifact, not a reviewed publication record; it should not be committed as source metadata or served as a verified abstract. Each page is separately addressable so future search snippets can cite the page they came from. Image-only/scanned pages may yield no text; OCR is a separate later stage and must retain its own method/status and page provenance. Encrypted or failed documents remain visible in the output with warnings rather than silently disappearing.

The extractor never changes original PDFs or the catalogue. A changed PDF produces a different SHA-256 and should trigger re-extraction/review. Extracted PDF metadata and text remain unverified until a reviewer checks them against the source.
