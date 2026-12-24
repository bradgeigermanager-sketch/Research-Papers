# Research Papers reading room

## Purpose

This repository now has a proposed GitHub Pages reading room that makes the existing collection easier to discover and read without changing or relocating source documents.

## Experience

- Search and filter the repository's document catalogue.
- Open PDFs in an embedded browser reader, with direct-open and download fallbacks.
- Read text, Markdown, LaTeX, BibTeX, and Python files in a selectable, line-wrapped reader.
- Open original repository files and their GitHub history.
- Use keyboard-accessible controls, visible focus indicators, semantic landmarks, and a skip link.
- Browse a machine-readable catalogue carrying file paths, sizes, blob identifiers, and the source revision used to generate it.

## Provenance and editorial limits

The catalogue is based on Git tree metadata at revision `e3d1bb12b8ce073693ce5058d906faffee7ad359`. It records file identity and format, not scholarly quality. It does not infer peer-review status, truth, authorship, or publication status. Similar names and duplicate-looking documents remain separate records until reviewed. Original source files are not altered by this portal work.

The initial inventory contains 293 files: 86 PDFs, 202 text/source files, and 5 other artifacts. The catalogue records exact repository paths and Git blob identifiers for traceability.

## Deployment

The Pages workflow deploys the repository root from `main` or manual dispatch. The intended address is:

`https://bradgeigermanager-sketch.github.io/Research-Papers/`

The URL is a candidate until Pages configuration, a successful deployment, and public availability are confirmed. The draft branch does not publish.

## Future improvements

1. Extract and validate PDF metadata (title, authors, date, abstract, DOI/URL, page count) without overwriting filenames.
2. Generate text/OCR derivatives where permitted, retain checksums and page-level provenance, and flag extraction failures.
3. Add curated subject collections and document-to-document relationships with explicit editorial review.
4. Provide citation exports and a paper detail page with source, revision, related files, and version history.
5. Add accessibility checks for PDF text layers, headings, language metadata, reading order, and image alternatives.
6. Add a scheduled catalogue refresh and drift report so new or changed files appear with traceable source revisions.

## Status

Proposed implementation on a draft branch. No merge or deployment has occurred.
