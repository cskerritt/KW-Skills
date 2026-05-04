"""
apply_tracked_changes.py

Apply Word tracked changes (insertions, deletions) and review comments to a
.docx file, then write a new .docx that, when opened in Microsoft Word,
displays the edits as native track changes and the flags as native comments.

This script is used by the kwvrs-surface-qa and kwvrs-content-qa skills to
produce reviewer-friendly .docx output that matches the QA Workflow Manual's
output spec (corrected .docx + summary, with edits visible and reversible).

Usage
-----
    python apply_tracked_changes.py \
        --input report.docx \
        --output report_qa.docx \
        --edits edits.json \
        --author "KWVRS Surface QA"

edits.json schema
-----------------
    {
      "edits": [
        {
          "find": "exact substring to locate (case-sensitive)",
          "replace": "replacement text, or empty string for a pure deletion",
          "context": "optional unique nearby text to disambiguate"
        }
      ],
      "comments": [
        {
          "find": "exact substring the comment should anchor to",
          "comment": "reviewer comment text",
          "context": "optional unique nearby text to disambiguate"
        }
      ]
    }

Notes
-----
- Edits and comments are matched against the visible text of paragraphs and
  table cells. The first occurrence after the optional `context` anchor is
  used. If `context` is omitted, the first occurrence in the document is
  used. Provide `context` whenever a phrase appears more than once.
- Edits are written as proper OOXML revisions (<w:ins>/<w:del>) so the
  reviewer can Accept or Reject them in Word.
- Comments are written into word/comments.xml and anchored with
  <w:commentRangeStart>/<w:commentRangeEnd>/<w:commentReference>.
- The script preserves all other formatting in the document. It only
  rewrites the runs that contain the matched text.
- If a `find` value cannot be located, the script logs the miss and
  continues; the JSON summary printed at the end lists any unresolved
  items so the caller can adjust and rerun.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sys
import zipfile
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from lxml import etree

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}
W = "{%s}" % W_NS

CONTENT_TYPES_PATH = "[Content_Types].xml"
DOCUMENT_PATH = "word/document.xml"
COMMENTS_PATH = "word/comments.xml"
RELS_PATH = "word/_rels/document.xml.rels"
SETTINGS_PATH = "word/settings.xml"


def qn(tag: str) -> str:
    return W + tag


def _read_zip(path: str) -> dict:
    with zipfile.ZipFile(path, "r") as zin:
        return {name: zin.read(name) for name in zin.namelist()}


def _write_zip(path: str, parts: dict) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in parts.items():
            zout.writestr(name, data)


def _parse_xml(data: bytes) -> etree._Element:
    return etree.fromstring(data)


def _serialize_xml(root: etree._Element) -> bytes:
    return etree.tostring(
        root, xml_declaration=True, encoding="UTF-8", standalone=True
    )


# ---------------------------------------------------------------------------
# Run/text utilities
# ---------------------------------------------------------------------------


def _iter_paragraphs(root: etree._Element):
    """Yield every <w:p> in document order, including those inside tables."""
    for p in root.iter(qn("p")):
        yield p


def _runs_text_map(paragraph: etree._Element) -> Tuple[str, List[Tuple[int, int, etree._Element]]]:
    """
    Build a flat string of the paragraph's visible text plus a parallel
    index map: each entry is (start_offset, end_offset, run_element).
    Only <w:t> text nodes inside <w:r> contribute to the visible text.
    Tabs and breaks are treated as a single space so character offsets stay
    aligned with run boundaries.
    """
    text_parts: List[str] = []
    index: List[Tuple[int, int, etree._Element]] = []
    cursor = 0
    for run in paragraph.findall(qn("r")):
        run_text = ""
        for child in run:
            tag = etree.QName(child).localname
            if tag == "t":
                run_text += child.text or ""
            elif tag in ("tab", "br"):
                run_text += " "
        if run_text:
            text_parts.append(run_text)
            index.append((cursor, cursor + len(run_text), run))
            cursor += len(run_text)
    return "".join(text_parts), index


def _split_run_at(run: etree._Element, local_offset: int) -> Tuple[etree._Element, etree._Element]:
    """
    Split a run at a given character offset into two sibling runs that share
    the original run's properties. The split happens inside whichever <w:t>
    contains the offset. Returns (left_run, right_run).
    """
    parent = run.getparent()
    idx = list(parent).index(run)

    rPr = run.find(qn("rPr"))
    left = etree.SubElement(parent, qn("r"))
    right = etree.SubElement(parent, qn("r"))
    parent.remove(left)
    parent.remove(right)

    if rPr is not None:
        left.append(copy.deepcopy(rPr))
        right.append(copy.deepcopy(rPr))

    consumed = 0
    placed_left = False
    for child in list(run):
        tag = etree.QName(child).localname
        if tag == "rPr":
            continue
        if tag == "t":
            text = child.text or ""
            if consumed + len(text) <= local_offset and not placed_left:
                left.append(copy.deepcopy(child))
                consumed += len(text)
            elif consumed >= local_offset:
                right.append(copy.deepcopy(child))
                consumed += len(text)
            else:
                cut = local_offset - consumed
                left_t = etree.SubElement(left, qn("t"))
                left_t.text = text[:cut]
                left_t.set(
                    "{http://www.w3.org/XML/1998/namespace}space", "preserve"
                )
                right_t = etree.SubElement(right, qn("t"))
                right_t.text = text[cut:]
                right_t.set(
                    "{http://www.w3.org/XML/1998/namespace}space", "preserve"
                )
                consumed += len(text)
                placed_left = True
        else:
            target = right if consumed >= local_offset else left
            target.append(copy.deepcopy(child))

    parent.remove(run)
    parent.insert(idx, right)
    parent.insert(idx, left)

    if not list(left):
        parent.remove(left)
        left = None  # type: ignore[assignment]
    if not list(right):
        parent.remove(right)
        right = None  # type: ignore[assignment]

    return left, right  # type: ignore[return-value]


def _extract_run_range(paragraph: etree._Element, start: int, end: int) -> List[etree._Element]:
    """
    Reshape the paragraph so the substring [start, end) corresponds exactly
    to a contiguous list of full <w:r> elements. Returns those runs.
    """
    text, index = _runs_text_map(paragraph)
    if start < 0 or end > len(text) or start >= end:
        return []

    # Split at the right boundary first so left-side splits don't shift end.
    for i in range(len(index) - 1, -1, -1):
        s, e, r = index[i]
        if s < end < e:
            local = end - s
            left, right = _split_run_at(r, local)
            break

    text, index = _runs_text_map(paragraph)
    for i, (s, e, r) in enumerate(index):
        if s < start < e:
            local = start - s
            left, right = _split_run_at(r, local)
            break

    text, index = _runs_text_map(paragraph)
    selected: List[etree._Element] = []
    for s, e, r in index:
        if s >= start and e <= end:
            selected.append(r)
    return selected


# ---------------------------------------------------------------------------
# Tracked-change wrapping
# ---------------------------------------------------------------------------


class RevisionState:
    def __init__(self, author: str, date: str):
        self.author = author
        self.date = date
        self.next_id = 1000
        self.next_comment_id = 0

    def take_id(self) -> str:
        self.next_id += 1
        return str(self.next_id)

    def take_comment_id(self) -> str:
        cid = str(self.next_comment_id)
        self.next_comment_id += 1
        return cid


def _make_ins(state: RevisionState, runs: List[etree._Element]) -> etree._Element:
    ins = etree.Element(qn("ins"))
    ins.set(qn("id"), state.take_id())
    ins.set(qn("author"), state.author)
    ins.set(qn("date"), state.date)
    for r in runs:
        ins.append(r)
    return ins


def _make_del(state: RevisionState, runs: List[etree._Element]) -> etree._Element:
    """Wrap runs in <w:del>, converting <w:t> children to <w:delText>."""
    delete = etree.Element(qn("del"))
    delete.set(qn("id"), state.take_id())
    delete.set(qn("author"), state.author)
    delete.set(qn("date"), state.date)
    for r in runs:
        for t in r.findall(qn("t")):
            t.tag = qn("delText")
            t.set(
                "{http://www.w3.org/XML/1998/namespace}space", "preserve"
            )
        delete.append(r)
    return delete


def _build_run(text: str, template: Optional[etree._Element]) -> etree._Element:
    run = etree.Element(qn("r"))
    if template is not None:
        rPr = template.find(qn("rPr"))
        if rPr is not None:
            run.append(copy.deepcopy(rPr))
    t = etree.SubElement(run, qn("t"))
    t.text = text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return run


# ---------------------------------------------------------------------------
# Locating matches
# ---------------------------------------------------------------------------


def _find_paragraph_match(
    paragraph: etree._Element, find: str, context: Optional[str]
) -> Optional[Tuple[int, int]]:
    text, _ = _runs_text_map(paragraph)
    if context:
        ctx_idx = text.find(context)
        if ctx_idx == -1:
            return None
        idx = text.find(find, ctx_idx)
    else:
        idx = text.find(find)
    if idx == -1:
        return None
    return idx, idx + len(find)


def _locate(root: etree._Element, find: str, context: Optional[str]):
    for paragraph in _iter_paragraphs(root):
        match = _find_paragraph_match(paragraph, find, context)
        if match is not None:
            return paragraph, match
    return None


# ---------------------------------------------------------------------------
# Edit application
# ---------------------------------------------------------------------------


def apply_edit(
    root: etree._Element,
    state: RevisionState,
    find: str,
    replace: str,
    context: Optional[str],
) -> bool:
    located = _locate(root, find, context)
    if located is None:
        return False
    paragraph, (start, end) = located
    target_runs = _extract_run_range(paragraph, start, end)
    if not target_runs:
        return False

    parent = target_runs[0].getparent()
    insert_idx = list(parent).index(target_runs[0])

    template_run = target_runs[0]

    for run in target_runs:
        parent.remove(run)

    if replace:
        ins_run = _build_run(replace, template_run)
        ins = _make_ins(state, [ins_run])
        parent.insert(insert_idx, ins)
        insert_idx += 1

    delete = _make_del(state, target_runs)
    parent.insert(insert_idx, delete)
    return True


def apply_comment(
    root: etree._Element,
    state: RevisionState,
    find: str,
    comment_text: str,
    context: Optional[str],
    comments_root: etree._Element,
) -> bool:
    located = _locate(root, find, context)
    if located is None:
        return False
    paragraph, (start, end) = located
    target_runs = _extract_run_range(paragraph, start, end)
    if not target_runs:
        return False

    parent = target_runs[0].getparent()
    first_idx = list(parent).index(target_runs[0])

    cid = state.take_comment_id()
    range_start = etree.Element(qn("commentRangeStart"))
    range_start.set(qn("id"), cid)
    range_end = etree.Element(qn("commentRangeEnd"))
    range_end.set(qn("id"), cid)
    ref_run = etree.Element(qn("r"))
    ref = etree.SubElement(ref_run, qn("commentReference"))
    ref.set(qn("id"), cid)

    parent.insert(first_idx, range_start)
    last_run = target_runs[-1]
    last_idx = list(parent).index(last_run)
    parent.insert(last_idx + 1, range_end)
    parent.insert(last_idx + 2, ref_run)

    comment_el = etree.SubElement(comments_root, qn("comment"))
    comment_el.set(qn("id"), cid)
    comment_el.set(qn("author"), state.author)
    comment_el.set(qn("date"), state.date)
    comment_el.set(qn("initials"), "QA")
    p = etree.SubElement(comment_el, qn("p"))
    r = etree.SubElement(p, qn("r"))
    t = etree.SubElement(r, qn("t"))
    t.text = comment_text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return True


# ---------------------------------------------------------------------------
# Comments part wiring
# ---------------------------------------------------------------------------


COMMENTS_TEMPLATE = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    b'<w:comments xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'
)


def _ensure_comments_part(parts: dict) -> etree._Element:
    if COMMENTS_PATH not in parts:
        parts[COMMENTS_PATH] = COMMENTS_TEMPLATE
        # Register content type
        ct_root = _parse_xml(parts[CONTENT_TYPES_PATH])
        ct_ns = "http://schemas.openxmlformats.org/package/2006/content-types"
        existing = ct_root.findall("{%s}Override" % ct_ns)
        already = any(
            o.get("PartName") == "/word/comments.xml" for o in existing
        )
        if not already:
            override = etree.SubElement(ct_root, "{%s}Override" % ct_ns)
            override.set("PartName", "/word/comments.xml")
            override.set(
                "ContentType",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml",
            )
            parts[CONTENT_TYPES_PATH] = _serialize_xml(ct_root)

        # Register relationship from document
        rels_root = _parse_xml(parts[RELS_PATH])
        rels_ns = "http://schemas.openxmlformats.org/package/2006/relationships"
        rels = rels_root.findall("{%s}Relationship" % rels_ns)
        already_rel = any(
            r.get("Target") == "comments.xml" for r in rels
        )
        if not already_rel:
            ids = [r.get("Id") for r in rels]
            n = 1
            while f"rId{1000 + n}" in ids:
                n += 1
            new_rel = etree.SubElement(rels_root, "{%s}Relationship" % rels_ns)
            new_rel.set("Id", f"rId{1000 + n}")
            new_rel.set(
                "Type",
                "http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments",
            )
            new_rel.set("Target", "comments.xml")
            parts[RELS_PATH] = _serialize_xml(rels_root)

    return _parse_xml(parts[COMMENTS_PATH])


# ---------------------------------------------------------------------------
# Settings: enable track changes when document is opened
# ---------------------------------------------------------------------------


def _enable_track_changes_setting(parts: dict) -> None:
    """Add <w:trackChanges/> so any further edits are also tracked."""
    if SETTINGS_PATH not in parts:
        return
    root = _parse_xml(parts[SETTINGS_PATH])
    if root.find(qn("trackChanges")) is None:
        track = etree.Element(qn("trackChanges"))
        root.append(track)
        parts[SETTINGS_PATH] = _serialize_xml(root)


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


def run(input_path: str, output_path: str, edits_path: str, author: str) -> dict:
    with open(edits_path, "r", encoding="utf-8") as f:
        edits_data = json.load(f)

    parts = _read_zip(input_path)
    if DOCUMENT_PATH not in parts:
        raise SystemExit("Input does not appear to be a .docx (no word/document.xml)")

    doc_root = _parse_xml(parts[DOCUMENT_PATH])
    comments_root = _ensure_comments_part(parts)

    state = RevisionState(
        author=author,
        date=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )

    summary = {"edits_applied": [], "comments_applied": [], "unresolved": []}

    for edit in edits_data.get("edits", []):
        find = edit.get("find", "")
        replace = edit.get("replace", "")
        context = edit.get("context")
        if not find:
            continue
        ok = apply_edit(doc_root, state, find, replace, context)
        if ok:
            summary["edits_applied"].append({"find": find, "replace": replace})
        else:
            summary["unresolved"].append({"type": "edit", "find": find})

    for comment in edits_data.get("comments", []):
        find = comment.get("find", "")
        text = comment.get("comment", "")
        context = comment.get("context")
        if not find or not text:
            continue
        ok = apply_comment(doc_root, state, find, text, context, comments_root)
        if ok:
            summary["comments_applied"].append({"find": find, "comment": text})
        else:
            summary["unresolved"].append({"type": "comment", "find": find})

    parts[DOCUMENT_PATH] = _serialize_xml(doc_root)
    parts[COMMENTS_PATH] = _serialize_xml(comments_root)
    _enable_track_changes_setting(parts)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    _write_zip(output_path, parts)
    return summary


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Path to source .docx")
    parser.add_argument("--output", required=True, help="Path to write the QA .docx")
    parser.add_argument("--edits", required=True, help="Path to edits.json")
    parser.add_argument(
        "--author", default="KWVRS QA Reviewer", help="Author name shown in revisions"
    )
    args = parser.parse_args(argv)
    summary = run(args.input, args.output, args.edits, args.author)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
