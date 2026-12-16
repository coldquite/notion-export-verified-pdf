#!/usr/bin/env python3
"""Inspect a PDF or apply a reviewed same-file link plan with PyMuPDF."""

import argparse
from collections import Counter
from hashlib import file_digest
import json
import math
import os
from pathlib import Path
import shutil
import tempfile

try:
    import pymupdf as pdf
except ImportError:
    raise SystemExit("Install PyMuPDF in the current Python environment to run pdf_check.py.")


def sha256(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def page_number(value, count):
    if type(value) is not int or not 1 <= value <= count:
        raise ValueError("Plan page numbers must be integers within the PDF.")
    return value - 1


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Plan coordinates must be finite numbers.")
    return value


def rect_key(rect):
    return tuple(round(value, 2) for value in rect)


def signature(link):
    """Compare actions independently of assigned annotation object numbers."""
    action = []
    for key, value in sorted(link.items()):
        if key in {"xref", "id"}:
            continue
        if isinstance(value, (pdf.Rect, pdf.Point)):
            value = rect_key(value)
        action.append((key, value))
    return tuple(action)


def geometry_issues(page, links):
    box = page.rect + (-0.5, -0.5, 0.5, 0.5)
    issues = []
    for kind, coords in page.get_bboxlog():
        if kind in {"fill-text", "stroke-text", "fill-image"} and not box.contains(pdf.Rect(coords)):
            issues.append({"kind": kind, "rect": rect_key(coords)})
    for link in links:
        if not box.contains(link["from"]) or link["from"].is_empty:
            issues.append({"kind": "link-bounds", "xref": link["xref"]})
    return issues


def inspect(path):
    pdf.TOOLS.reset_mupdf_warnings()
    counts = Counter()
    sizes = Counter()
    issues = []
    with pdf.open(path) as doc:
        if not doc.is_pdf or doc.needs_pass:
            raise ValueError("Inspection requires a readable PDF.")
        for page in doc:
            links = page.get_links()
            sizes[(
                rect_key(page.mediabox), rect_key(page.cropbox), rect_key(page.rect), page.rotation
            )] += 1
            counts["image_occurrences"] += len(page.get_image_info())
            counts["link_annotations"] += len(links)
            counts["internal_goto"] += sum(link["kind"] == pdf.LINK_GOTO for link in links)
            counts["external_uri"] += sum(link["kind"] == pdf.LINK_URI for link in links)
            flags = geometry_issues(page, links)
            flags.extend(
                {"kind": "invalid-goto-page", "xref": link["xref"]}
                for link in links
                if link["kind"] == pdf.LINK_GOTO and not 0 <= link["page"] < len(doc)
            )
            issues.extend({"page": page.number + 1, **flag} for flag in flags)
        return {
            "source_sha256": sha256(path),
            "pages": len(doc),
            "page_sizes_pt": [
                {
                    "media_box": media_box, "crop_box": crop_box, "visible_rect": visible_rect,
                    "rotation": rotation, "pages": count,
                }
                for (media_box, crop_box, visible_rect, rotation), count in sizes.items()
            ],
            "outline_entries": len(doc.get_toc()),
            "parser_repaired": doc.is_repaired,
            "parser_warning_lines": len(pdf.TOOLS.mupdf_warnings().splitlines()),
            "counts": dict(counts),
            "review_candidates": issues,
        }


def prepare(doc, plan, original):
    if not isinstance(plan, list) or not plan:
        raise ValueError("Provide a nonempty links array.")
    removed = {}
    additions = []
    allowed = {"page", "replace_xref", "rect", "target_page", "target_y"}
    for item in plan:
        if not isinstance(item, dict) or item.keys() - allowed:
            raise ValueError("Unrecognized plan entry.")
        page = page_number(item["page"], len(doc))
        target = page_number(item["target_page"], len(doc))
        y = round(number(item["target_y"]), 2)
        xref = item.get("replace_xref")
        old = None
        if xref is not None:
            if type(xref) is not int or xref <= 0 or (page, xref) in removed:
                raise ValueError("Invalid or repeated replacement xref.")
            old = next((link for link in original[page] if link["xref"] == xref), None)
            if old is None or old["kind"] not in {pdf.LINK_URI, pdf.LINK_GOTO}:
                raise ValueError(f"Missing or unsupported annotation on page {page + 1}, xref {xref}.")
            removed[page, xref] = old
        coords = item.get("rect")
        if coords is None and old is None:
            raise ValueError("Additions require a rect.")
        raw_rect = old["from"] if coords is None else [number(value) for value in coords]
        rect = pdf.Rect(rect_key(raw_rect))
        if rect.is_empty or not doc[page].rect.contains(rect):
            raise ValueError(f"Link rectangle falls outside page {page + 1} or is empty.")
        if not 0 <= y <= doc[target].rect.height:
            raise ValueError(f"Destination falls outside page {target + 1}.")
        additions.append((page, {
            "kind": pdf.LINK_GOTO, "from": rect, "page": target, "to": pdf.Point(0, y), "zoom": 0.0
        }))
    occupied = [
        [link["from"] for link in links if (page, link["xref"]) not in removed]
        for page, links in enumerate(original)
    ]
    for page, link in additions:
        rect = link["from"]
        for other in occupied[page]:
            overlap = (rect & other).get_area()
            if overlap > 0.35 * min(rect.get_area(), other.get_area()):
                raise ValueError(f"Link click areas substantially overlap on page {page + 1}.")
        occupied[page].append(rect)
    return removed, additions


def verify(before, after, expected):
    if len(before) != len(after) or after.is_repaired:
        raise ValueError("Output did not reopen cleanly with the original page count.")
    if before.get_toc(simple=False) != after.get_toc(simple=False):
        raise ValueError("The PDF outline changed.")
    if before.resolve_names() != after.resolve_names():
        raise ValueError("Named destinations changed.")
    matrix = pdf.Matrix(0.5, 0.5)
    for index, (old, new) in enumerate(zip(before, after, strict=True)):
        if Counter(map(signature, new.get_links())) != expected[index]:
            raise ValueError(f"Unexpected link inventory on page {index + 1}.")
        if old.mediabox != new.mediabox or old.cropbox != new.cropbox or old.rotation != new.rotation:
            raise ValueError(f"Page geometry changed on page {index + 1}.")
        if old.read_contents() != new.read_contents() or old.get_text() != new.get_text():
            raise ValueError(f"Page content changed on page {index + 1}.")
        if old.get_pixmap(matrix=matrix).samples != new.get_pixmap(matrix=matrix).samples:
            raise ValueError(f"Page rendering changed on page {index + 1}.")


def patch(source, plan_path, destination):
    if destination.exists() or destination.is_symlink() or destination.resolve() == source.resolve():
        raise ValueError("Choose an unused output filename.")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(dir=destination.parent) as directory:
        working = Path(directory) / "patched.pdf"
        snapshot = Path(directory) / "original.pdf"
        shutil.copyfile(source, snapshot)
        if plan["source_sha256"] != sha256(snapshot):
            raise ValueError("Source SHA-256 differs from the plan. Rebuild the plan.")
        shutil.copyfile(snapshot, working)
        with pdf.open(snapshot) as before, pdf.open(working) as output:
            if not before.is_pdf or before.needs_pass or before.is_repaired or before.get_sigflags() > 0:
                raise ValueError("Patching requires an unsigned, readable PDF with an intact structure.")
            if not output.can_save_incrementally() or any(page.rotation for page in before):
                raise ValueError("Patching requires an incrementally writable PDF with unrotated pages.")
            original = [page.get_links() for page in before]
            removed, additions = prepare(before, plan["links"], original)
            expected = [
                Counter(signature(link) for link in links if (page, link["xref"]) not in removed)
                for page, links in enumerate(original)
            ]
            retained = {}
            for item, (page, link) in zip(plan["links"], additions, strict=True):
                ref = item.get("replace_xref")
                if ref is None:
                    output[page].insert_link(link)
                else:
                    # Keep the annotation object referenced by the structure tree.
                    retained[ref] = before.xref_get_key(ref, "StructParent")
                    target = output[link["page"]]
                    point = link["to"] * ~target.transformation_matrix
                    action = f"<< /S /GoTo /D [{target.xref} 0 R /XYZ {point.x:f} {point.y:f} 0] >>"
                    output.xref_set_key(ref, "A", action)
                    if "Dest" in output.xref_get_keys(ref):
                        output.xref_set_key(ref, "Dest", "null")
                    if "rect" in item:
                        rect = link["from"] * ~output[page].transformation_matrix
                        output.xref_set_key(ref, "Rect", "[" + " ".join(map(str, rect)) + "]")
                expected[page][signature(link)] += 1
            output.saveIncr()
        with pdf.open(snapshot) as before, pdf.open(working) as result:
            verify(before, result, expected)
            for ref, parent in retained.items():
                if result.xref_get_key(ref, "StructParent") != parent:
                    raise ValueError(f"Accessibility tag changed for annotation {ref}.")
        os.link(working, destination)
    return {
        "output": str(destination),
        "pages": len(expected),
        "replacement_annotations": len(removed),
        "written_goto_annotations": len(additions),
        "rendering_unchanged": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("inspect", help="Scan dimensions, links, images, and bounds.")
    scan.add_argument("pdf", type=Path)
    edit = commands.add_parser("patch", help="Apply a reviewed same-file GoTo plan and verify it.")
    edit.add_argument("pdf", type=Path)
    edit.add_argument("plan", type=Path)
    edit.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = inspect(args.pdf) if args.command == "inspect" else patch(args.pdf, args.plan, args.output)
    except (KeyError, ValueError, TypeError, RuntimeError, OSError) as error:
        parser.exit(1, f"PDF check failed: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
