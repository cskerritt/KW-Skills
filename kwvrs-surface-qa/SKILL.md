---
name: kwvrs-surface-qa
description: >-
  Performs Tier 1 Surface QA on a KWVRS report (.docx) using the firm's
  official Appendix A prompt from the QA Workflow Manual. Non-substantive
  scope: spelling, grammar, punctuation, date standardization,
  placeholder and carryover text, formatting consistency,
  name/date/label consistency, missing citations (presence only),
  duplicate text, structural completeness. Does not evaluate opinions,
  methodology, codes, or reasoning, those belong to Content QA. Trigger
  whenever the user asks to "run Surface QA," "do Tier 1 QA,"
  "proofread this report," "check for typos and formatting," "run
  Appendix A," or otherwise requests a presentational or mechanical
  review of a KWVRS Vocational, Life Care Plan, or Economic Damages
  report. Also trigger for partial requests like "fix dates," "find
  placeholders," or "check for carryover text." Produces a copy of the
  report with edits applied as Word tracked changes and flags written
  as Word comments, plus a structured summary.
---

# KWVRS Surface QA (Tier 1)

This skill executes the Surface QA tier defined in Section 3.1 and
Appendix A of the KWVRS Quality Assurance Workflow Manual. Surface QA is
the first human review layer in the firm's QA pipeline. Its job is to
catch presentational, mechanical, and formatting errors that undermine
professionalism, without touching anything substantive.

The output is a reviewer-ready .docx with edits visible as native Word
tracked changes (so the expert can Accept or Reject each one) and any
issues that need expert attention written in as Word comments anchored to
the relevant text. A plain-text summary accompanies the file.

The official prompt for this tier is `references/appendix_a_prompt.md`.
That document is the source of truth for what is in scope and what is
not. Read it before starting if anything below is ambiguous.

## When this skill applies

Use it whenever a KWVRS report needs Tier 1 review. Typical triggers:

- "Run Surface QA on this report."
- "Do a Tier 1 review."
- "Proofread this VE / LCP / damages report for me."
- "Find placeholder text and date inconsistencies."
- "Use the Appendix A prompt."

If the user asks for review of opinions, methodology, internal
consistency between sections, code accuracy, or whether a conclusion is
supported, that is Content QA (Tier 2), not Surface QA. The two tiers
are deliberately separate per the manual. If the request appears to mix
the two, ask which tier the user wants, or recommend running Content QA
(`kwvrs-content-qa`) so substantive issues are also covered.

## Inputs the skill needs

Before starting, confirm the inputs. Ask for any that are missing rather
than guessing.

1. The report file as .docx. Surface QA is run on a substantially
   complete draft, not a rough working copy.
2. Report type if not obvious from the file: Vocational Expert (VE),
   Life Care Plan (LCP), or Economic Damages.
3. Reviewer name to attribute to the tracked changes and comments.
   Default to "KWVRS Surface QA" if the user does not specify.

If the file is a .doc, .pages, or PDF, ask the user to convert to .docx
first. The tracked-changes helper only operates on the OOXML format.

## How the review is organized

Apply the scope from Appendix A exactly. The numbered list below
mirrors the appendix and should be the structure used for the summary
returned to the user.

1. Spelling, grammar, and punctuation. Mechanical corrections only.
2. Date standardization to "Month Day, Year" when the intended date is
   clear. Flag dates that are inconsistent or potentially incorrect
   rather than guessing.
3. Placeholder and carryover text. Anything matching patterns like
   "[INSERT NAME]", "XXX", "TKTK", a different evaluee's name, or
   leftover template language.
4. Formatting consistency. Headings, table layout, spacing,
   indentation, page break logic.
5. Name, date, and label consistency. Evaluee name, date of birth,
   date of injury, and identifying information must agree across the
   document.
6. Missing citations. Flag where a citation, source, or reference is
   visibly expected but absent. Do not evaluate the quality of
   citations that exist.
7. Duplicate text. Passages repeated unintentionally.
8. Structural completeness. Sections that the document's own table of
   contents or heading structure indicates should exist but are
   missing or empty.

Items explicitly out of scope (do not review):
- Whether expert opinions or conclusions are supported.
- Whether methodology is appropriate.
- Internal analytical consistency, for example whether vocational
  opinions align with medical restrictions.
- Adequacy or accuracy of SOC, DOT, or O*NET codes, or wage data.
- Whether the report's reasoning is sound.

When a Surface QA pass surfaces something that looks substantive
(contradiction between sections, an opinion that does not appear
supported, suspicious code), do not edit it. Note it briefly at the end
of the summary as "For Content QA reviewer's attention," then keep the
formal output focused on Surface QA scope. This matches the manual's
boundary rule that Surface QA reviewers note potential substantive
issues for the next tier rather than acting on them.

## Optional report-type focus

If the report type is known, skim
`references/report_type_focus.md` for the items most likely to harbor
mechanical errors in that report type. That file does not expand the
scope, it just suggests where to look.

## Procedure

The procedure has two phases: read the report and decide on the edits
and comments, then apply them with the tracked-changes helper.

### Phase 1: Read and plan

1. Read the report end to end. The first read is for orientation and
   for building a list of evaluee identifiers (name, DOB, DOI, case
   caption) so consistency checks have an anchor.
2. On the second pass, work through the eight scope categories in
   order. Keep two running lists:
   - **Edits**: items where the correction is clear and mechanical.
     Each edit is a `find` string (the exact substring as it appears
     in the document) and a `replace` string (the corrected text, or
     an empty string if the text should be deleted entirely).
   - **Comments**: items the expert needs to look at: ambiguous dates,
     missing citations, possible carryover text whose original intent
     is unclear, suspected duplicates, structural gaps. Each comment
     is a `find` string the comment should anchor to and a `comment`
     string with the reviewer note.
3. When the same phrase appears more than once and only one occurrence
   needs to be touched, include a `context` field with a unique
   nearby phrase so the helper anchors to the right occurrence. The
   helper looks for `context` first, then for `find` after that
   point.
4. Keep edit text faithful to the source. Do not rewrite for style.
   Surface QA changes the smallest amount of text needed to fix the
   mechanical issue.

### Phase 2: Apply edits and produce output

Use the bundled helper at `scripts/apply_tracked_changes.py`. It writes
edits as proper OOXML revisions (`<w:ins>` / `<w:del>`) so the expert
can Accept or Reject each change in Word, and writes comments into
`word/comments.xml` so they appear in the Word review pane.

Build an `edits.json` like this:

```json
{
  "edits": [
    {"find": "January 15 2025", "replace": "January 15, 2025"},
    {"find": "[INSERT EVALUEE NAME]", "replace": "Jane Doe"},
    {"find": "the the patient", "replace": "the patient",
     "context": "during the most recent evaluation"}
  ],
  "comments": [
    {"find": "Bureau of Labor Statistics",
     "comment": "Citation for this BLS figure appears missing in the surrounding paragraph. Please add or confirm.",
     "context": "wage projections for the 25th percentile"},
    {"find": "[Date of Injury]",
     "comment": "Placeholder still present. Please confirm the date of injury."}
  ]
}
```

Then run:

```bash
python scripts/apply_tracked_changes.py \
  --input "<path to source report>.docx" \
  --output "<path to output>_SurfaceQA.docx" \
  --edits edits.json \
  --author "KWVRS Surface QA"
```

The script prints a JSON summary listing edits applied, comments
applied, and any items that could not be located (those need a more
specific `find` or `context` and a rerun).

If `python-docx` or `lxml` is missing, install with
`pip install --break-system-packages python-docx lxml`. The helper
itself only depends on `lxml`.

### Phase 3: Write the summary

Return a summary in the structure Appendix A specifies. Use these
exact section headings so the output is consistent across reviewers:

```
# Surface QA Summary, [report identifier]

## Edits Applied
### Spelling and grammar
- ...

### Punctuation
- ...

### Dates
- ...

### Placeholders and carryover text
- ...

### Formatting
- ...

## Items Flagged for Review
### [Section name in the report]
- [Brief description of the flag and why it matters mechanically.]

## For Content QA reviewer's attention (if any)
- [Anything that looks substantive but was deliberately not edited.]
```

Keep the tone neutral and objective. Do not use em dashes; use commas
or hyphens. Cite the report section name when describing a flag so the
expert can locate it without searching.

## Deliverables to the user

Produce two outputs:

1. The QA'd .docx (filename suffix `_SurfaceQA.docx`), saved to the
   workspace folder so the user can open it.
2. The summary above as a plain message in the chat. If the user
   prefers a file copy of the summary, also save it as a .md file
   alongside the .docx.

Per the Cowork file-handling rules, save the .docx to the user's
outputs folder and share a `computer://` link so they can open it.

## Boundary reminders

- Surface QA reviewers identify and flag presentational issues. They
  do not independently change expert analysis, methodology, or
  conclusions. The manual is explicit on this: experts own the
  substance, not reviewers.
- AI is required before human QA, not a substitute for it. This skill
  is the AI pre-pass for Tier 1. The human Surface QA reviewer
  (currently Christy or Courtney per the manual) still completes the
  human review using the corrected file and summary.
- If the report appears to be a rough draft with extensive missing
  content, stop before applying tracked changes and tell the user.
  Surface QA on a draft that is not substantially complete produces
  noisy output.

## Compatibility

- Requires Python 3.9+ with `lxml` available in the workspace shell.
- Operates on .docx (OOXML). Other formats need conversion first.
