# Export and verification

## Choose the export route

1. Use Notion's native PDF export when possible. Select the intended database view, everything in scope, paper size and scale, and include subpages when requested and available. Some exports arrive in a ZIP, and a failed PDF export can return HTML. Inspect archive contents. [Notion export documentation](https://www.notion.com/help/export-your-content) Extract only relevant files to a private working directory and reject unsafe archive paths or links.
2. If the connector reads pages but does not export PDFs, use the actual Notion export UI with authorized access or a fresh export from the user. If native PDF generation fails, try a page-level export or a bounded split when the contract permits it. Prefer a complete HTML export with local original assets for a fallback. Use print CSS to control margins, table breaks and image sizing. Preserve selectable text. Compare with the approved PDF and disclose meaningful changes. Avoid silently scaling a different paper format and presenting it as a native export.
3. Check physical dimensions using PDF metadata per page. A3 is nominally 297 × 420 mm, A4 is 210 × 297 mm, and Tabloid is 11 × 17 in. Allow normal exporter rounding. Check rotation, CropBox and MediaBox; honor any intentionally mixed page sizes. Keep page numbers and section order on regeneration.

## Link after pagination

- Build destination targets on the fresh PDF. Combine source UUIDs and IDs with exact text, column position, and local context. Match full row or paragraph sequences where repeated labels and split lines make word search ambiguous. Use current coordinates only.
- Map a heading, row start, or protocol fragment to a same-file PDF GoTo at its page and vertical position. Leave enough preceding context to see the definition. Preserve native outline and named destinations where available. For duplicate labels, use source semantics before coordinates.
- Place click rectangles over the visible text. For wrapped text, use one rectangle per visible segment when needed, and count distinct references separately if reporting both metrics. If one annotation spans several explicit references, remove it before adding separate rectangles. Preserve external links including relevant fragments and query parameters. Do not convert an external URL solely because its label resembles an internal ID.
- Compare drawing streams, extracted text, and rendered pages before and after link-only edits. Verify source and destination pages, rectangles, target context, and video URLs in the reopened result. Preserve native table-of-contents links and document structure when the PDF library supports them. If a tool rewrites or loses structure, use a safer editing method or disclose it.

## Validate content and presentation

- Build expectations from the authoritative page or complete export. Check sections and changed passages in order. Compare table headers, row and column counts, meaningful blank cells and text. For multipage tables, reconcile continuations in order and check both horizontal overflow and missing last lines.
- Compare ordered figures and captions to the source, not just total image objects. One figure can use multiple PDF objects, and repeated screenshots may reuse one object. Verify replacements with raster comparison or an appropriate perceptual check that allows for compression or transparent backgrounds. Render the PDF locally without network access to inspect visuals. A URL, placeholder, or list of image filenames does not satisfy a request for an embedded screenshot. Video can remain an external link unless the user asks for a different deliverable.
- Review title and ordinary pages, each distinct table layout, transitions, dense pages, altered pages and all overflow candidates. Inspect at readable scale. Use page-box geometry as a flag, and check intentional bleed or crop against the reference.
- Use internal link and image inventory counts only as diagnostic signals. For external links, a syntactically valid or intentionally preserved URL is distinct from a live and authorized destination. Only check live availability when requested or necessary and access permits it. Avoid sending private URLs to unrelated services.
- Release only after the checks required by the request pass, or label an actionable partial result and identify the exact missing item or failing check.

## Local tool

Run `python /path/to/scripts/pdf_check.py inspect input.pdf` with Python 3.11+ and PyMuPDF for media and crop boxes, visible dimensions, link and image occurrence counts, malformed or out-of-bounds link flags, and bounds candidates. It omits URI strings and page text from output. This scan does not detect missing table cells or prove semantic destinations.

For a reviewed, unrotated native PDF, create an explicit plan. Coordinates are unrotated PDF points in PyMuPDF's top-left coordinate space. Pages in the plan are 1-based and annotation xrefs come from the same PDF's `get_links()`. Use the source SHA-256 from inspection to prevent stale plans.

```json
{
  "source_sha256": "<SHA-256 from inspect>",
  "links": [
    {
      "page": 2,
      "replace_xref": 123,
      "target_page": 7,
      "target_y": 148.5
    },
    {
      "page": 4,
      "rect": [93, 214, 127, 226],
      "target_page": 2,
      "target_y": 64
    }
  ]
}
```

Run `python /path/to/scripts/pdf_check.py patch input.pdf links.json output.pdf`. For split regions, include `replace_xref` in the first entry only and supply each segment's rectangle explicitly. Omitting `rect` on a replacement reuses the original rectangle. Plan entries create same-file GoTo links only. The patch command verifies the exact link inventory, outlines, page boxes, extracted text, and rendered pages. Inspect the final result separately for content and layout fidelity. For signed PDFs, rotated pages, merges, or editing that requires other actions, use a purpose-built method.
