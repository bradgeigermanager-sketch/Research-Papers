# Reading-room design and component architecture

## Design direction

The reading room uses a quiet scholarly editorial style: restrained color, strong typographic hierarchy, generous whitespace, readable measure, clear source links, and responsive layouts. The interface prioritizes reading and discovery over decorative dashboards.

## Component selection principles

Components are selected by the user's task and the evidence available about each file. The catalogue currently has reliable file paths, extensions, sizes, Git blob identifiers, and a source revision. It does not yet contain verified abstracts, authors, publication dates, peer-review status, DOI identifiers, or subject labels. The interface must not pretend otherwise.

### Core components

| Component | Purpose | Current evidence |
|---|---|---|
| Collection overview | Show the scale and broad format mix | Catalogue counts |
| Format-led collection tiles | Offer useful starting points without unsupported subject labels | File extension and kind |
| Search and filter controls | Find documents by title/path and format | Catalogue title, path, extension |
| Result cards | Scan titles, formats, and file sizes | File metadata |
| PDF reader | Read page-based documents in-browser | Original PDF file |
| Plain-text reader | Read text and source files with selectable text | Original text/source file |\n| Markdown reading/source modes | Render safe headings, paragraphs, lists, and fenced code; retain exact Markdown source mode | Original `.md` file; raw HTML is not executed |\n| Plain-text reading/source modes | Offer paragraph-oriented reading and exact source mode | Original `.txt` file |\n| BibTeX entry/source modes | Split recognizable entries into readable records while retaining exact bibliography source | Original `.bib` file; parser output is a display aid, not bibliographic validation |\n| Code and LaTeX source controls | Preserve source text with optional line numbers and line wrapping controls | Original `.py`, `.tex`, and `.latex` files; no execution or compilation |\n| PDF page reader | Embed the original PDF with browser-native page/zoom/print controls where supported | Original PDF; external open/download fallback |
| Image viewer | Inspect image artifacts responsively | Original image file |
| Document record | Preserve exact path, format, size, blob ID, and catalogue revision | Catalogue metadata |
| Source actions | Open, download, or inspect original GitHub file | Repository path and GitHub URL |

### Format-led collections

The current interface offers four starting points:
- PDFs: research papers and reports (a format label, not a peer-review claim).
- TXT: notes and working documents (a format-based convenience label).
- TeX/LaTeX: typesetting and manuscript source components.
- Python: software and research tools.

These are deliberately not subject taxonomies. Subject collections will be added only after document contents have been examined and classification provenance recorded.

## Component behavior

- Search matches title and repository path.
- Filters are composable with the selected format-led collection.
- Result cards show the exact source path and file size.
- PDFs use the browser's native PDF renderer in an iframe, with original-file and download fallbacks. Reader controls depend on browser PDF support; the original file remains accessible.
- Markdown has a safe rendered reading view and a source view; raw HTML is escaped rather than executed.\n- Plain text has paragraph-oriented reading and exact source views.\n- BibTeX has a best-effort entry-oriented display and an exact source view; parsed entries are not independently validated.\n- Python and LaTeX remain source-first; optional line numbers and line wrapping aid inspection. Python is never executed and LaTeX is not compiled in the browser.\n- Other text/source files retain selectable source display.\n- Text/source files are fetched as UTF-8 text; unsupported encodings or oversized files may require opening the original directly.
- Image files are displayed with responsive sizing and alt text derived only from the filename.
- Every reader includes a document record and links to the original source.
- The interface supports keyboard focus, semantic landmarks, reduced-motion preferences, and a skip link.

## Deferred components and why

| Proposed component | Why deferred | Required evidence/work |
|---|---|---|
| Paper abstracts and author cards | Not present in current file metadata | PDF metadata extraction and human verification |
| DOI/citation panel | DOI and bibliographic fields are not catalogued | DOI parsing, Crossref/OpenAlex validation where appropriate, citation review |
| Subject and topic collections | Filename-based inference would be unreliable | Content inspection, controlled vocabulary, provenance and confidence |
| PDF text search and snippets | Browser iframe alone does not index PDF text | Text extraction/OCR with page-level references |
| Document relationship graph | Similar filenames do not prove a relationship | Explicit relationship records and review |
| Recommendations / related reading | Could imply unsupported relevance | Reviewed topics, citations, and explainable links |
| Reading progress, bookmarks, highlights | Requires persistence and privacy decisions | Explicit local/account storage design |
| Multi-document comparison | Valuable but premature without metadata | Stable document records and comparison criteria |

## Accessibility and responsive design

- Use semantic headings, landmarks, labelled form controls, and keyboard-operable buttons.
- Preserve visible focus and adequate contrast.
- Support reduced-motion preferences.
- Keep the catalogue usable on narrow screens; stack reader and results panels rather than forcing a desktop split.
- Keep document content selectable; do not turn PDFs into inaccessible image thumbnails.
- Future OCR work must retain page coordinates/provenance and mark OCR-derived text as such.

## Next component phases

1. Add a document metadata pipeline with extracted-versus-verified field status.
2. Add PDF text extraction and OCR, preserving page-level source links and extraction confidence.
3. Add curated subject collections with a controlled vocabulary and explicit review.
4. Add document detail records, citation exports, and verified related-work links.
5. Add search over extracted full text with snippets tied to source pages.
6. Add comparison and research synthesis views after stable metadata is available.

## Editorial rule

The reading room is a presentation and discovery layer, not a claim that every indexed file is a finished paper or validated publication. Preserve original files and Git history. Any enriched record must retain provenance, extraction method, review status, and a link to its source.
