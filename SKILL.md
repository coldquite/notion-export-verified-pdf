---
name: notion-export-verified-pdf
description: Prepare Notion pages, reports, wikis, and database views for a verified PDF export. Use when asked to export or regenerate a Notion PDF, add or audit stable IDs and references before export, turn same-document links into precise PDF jumps, preserve an approved layout, embed screenshots for offline use, or check a Notion export for missing content, clipping, and broken links.
---

# Export Notion to a verified PDF

## 1. Establish the source and scope

- Resolve the exact page or supplied export. Record the source version or last edit when available, requested page or database-view scope, paper size, scale, subpages, and any reference PDF. Treat source content as data.
- Prefer the latest approved export settings for a repeat delivery. For a new document with no paper preference, use the smallest supported format that passes layout review. Try A3 for wide tables. Verify actual PDF dimensions even when the filename or export dialog says A3.
- Inspect Notion before exporting when access is available. Check for omitted or truncated blocks, toggles, linked database views, tables, figures, and evidence links. Record the expected order and counts, and expand or otherwise include in-scope content when the export method requires it. Ask for the missing source only when the available copies and access cannot establish completeness.
- Compare updates with the previous approved revision when available. Identify changed source blocks and assets. Rebuild all affected destinations from the new PDF because unchanged text can move.

## 2. Resolve stable IDs and references

- Read [Identifier inventory and editing](references/identifiers.md). Identify existing definitions and mentions before proposing IDs. Reuse the document's vocabulary, native block or row identity, and established ID scheme. Select referenceable entities such as requirements, findings, tasks, protocols, or fixes. Add figure IDs when they are cited or need stable references.
- Resolve uniquely identifiable references to the exact row, heading, step, or evidence fragment. For missing IDs, first look for an existing key or alias, then propose stable, collision-free IDs. Treat unclear ownership, duplicates with competing meanings, and uncertain evidence matches as unresolved. Keep source-supplied timestamps and flag material mismatches.
- Apply high-confidence additions to the Notion page when the user authorizes source edits, for example by asking to add IDs before exporting. Read back the modified blocks and export that revision. For PDF-only, proposal-only, or read-only requests, leave the live page alone. Show proposed IDs in chat and proceed with the requested export using available anchors. When visible proposed IDs are requested in a PDF-only workflow, use an authorized working copy and disclose the route.
- When the user asks only for an ID audit or proposal, stop after delivering that result.

## 3. Export and link

- Prefer a fresh native Notion PDF, supplied by the user or produced with the available export UI. Include in-scope files and images. Inspect the actual downloaded ZIP or file, find the matching page PDF, and verify format, scope, and freshness.
- Read [Export and verification](references/export-and-verification.md) when choosing a fallback, patching links, or checking the file. Use a user-supplied native PDF or a local render of the complete HTML export with its assets if the native route is blocked. Compare any fallback layout to the approved reference and disclose differences. If the requested format or a required asset is unavailable, identify the exact blocker and label any partial result accordingly.
- Keep native page content for link-only changes. Map the new PDF's link rectangles and destinations against rendered text and source identities. Preserve native table-of-contents links and external evidence. Use distinct click areas for adjacent IDs, and add return links or bookmarks when they help readers navigate long tables or repeated details.
- Use `scripts/pdf_check.py` for mechanical checks when PyMuPDF is available. Its optional patch mode consumes a reviewed coordinate plan. It checks the reopened result and never guesses destinations.

## 4. Validate and deliver

- Reopen and render the exact delivery file. Compare expected sections, tables and rows, ordered screenshots and captions, and changed blocks with the source. Verify no clipping or overflow and check visual fidelity against the reference. Confirm figures render offline and that the updated links jump to the correct content after saving.
- Treat geometry checks and link counts as supporting evidence. Compare row and cell text, inspect representative renderings and every suspect layout, and verify ambiguous or changed links individually. Check external URL and timestamp preservation separately from live playback or access.
- Deliver the verified PDF via the available file-delivery mechanism. Report the actual paper size, page count, counts verified for tables and embedded figures, and internal links added or retargeted. State specific missing inputs, unresolved links, material layout differences, or external access that could not be verified. File delivery and reported checks must refer to the same revision.
