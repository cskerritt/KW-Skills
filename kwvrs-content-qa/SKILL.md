---
name: kwvrs-content-qa
description: >-
  Tier 2 Expert-Level Content QA on a KWVRS report (.docx) using the
  firm's Appendix B prompt. Evaluates analytical integrity, internal
  consistency, evidentiary support, citation adequacy, methodology, and
  defensibility, and flags items for escalation. Also runs a secondary
  mechanical pass. Per the manual, this is the expert's required AI
  pre-submission check (Step 2). Trigger when the user asks to "run
  Content QA," "do Tier 2 QA," "expert-level review," "audit the
  report," "QC the report," "verify the analysis," "check internal
  consistency," "review for defensibility," "run Appendix B,"
  "pre-submission AI check," or any request involving whether opinions
  are supported, methodology is sound, codes (DOT, SOC, O*NET) and
  numbers cross-reference, or anything should escalate. Applies to KWVRS
  VE, LCP, and Economic Damages reports. Produces a .docx with
  mechanical edits as tracked changes, substantive concerns as anchored
  comments, plus a structured summary with an escalation section.
---

# KWVRS Content QA (Tier 2)

This skill executes the Content QA tier defined in Section 3.2 and
Appendix B of the KWVRS Quality Assurance Workflow Manual. Content QA is
the expert-level review stage. It evaluates whether the report holds
together analytically: are conclusions supported, are sections
internally consistent, are codes and numbers cross-referenced, is the
methodology defensible, and does anything need to escalate?

The same skill is the expert's required AI pre-check before submitting
the report to the formal QA pipeline (Step 2 of the workflow). The
manual recommends the Content QA prompt for that pre-check because it
catches both substantive and mechanical issues before the report enters
human review.

The output is a reviewer-ready .docx with mechanical edits visible as
native Word tracked changes, substantive concerns written in as Word
comments anchored to the relevant text, and a structured summary that
ends with a dedicated escalation section.

The official prompt for this tier is `references/appendix_b_prompt.md`.
That document is the source of truth for what is in scope. Read it before
starting if anything below is ambiguous.

## When this skill applies

Use it whenever a KWVRS report needs Tier 2 review or when an expert
needs the required pre-submission AI check. Typical triggers:

- "Run Content QA on this report."
- "Do a Tier 2 review."
- "Pre-submission AI check, please."
- "Audit the analysis in this VE / LCP / damages report."
- "Verify internal consistency and citations."
- "Check whether the conclusions are supported."
- "Use the Appendix B prompt."

If the user only wants spelling, grammar, formatting, and presentation
review, that is Surface QA (Tier 1), use `kwvrs-surface-qa` instead.
The two tiers are deliberately distinct in the manual and should not be
conflated.

## Inputs the skill needs

Before starting, confirm the inputs. Ask for any that are missing rather
than guessing.

1. The report file as .docx. Content QA assumes a substantially complete
   draft, not a rough working copy.
2. Report type: Vocational Expert (VE), Life Care Plan (LCP), or
   Economic Damages. The substantive checks vary by type, see
   `references/report_type_review_focus.md`.
3. The reviewer or expert role context. The same skill is used by:
   - The expert running their own pre-submission AI check (Step 2).
   - The Tier 2 Content QA reviewer running their AI pre-pass (Step 7).
   In either case, output is the same; only the framing of the chat
   summary changes slightly. Default to "Tier 2 Content QA Reviewer"
   if not specified.
4. Supporting documents if cross-referencing is needed (medical
   summary, VE report when reviewing an LCP or damages report, the
   firm's interview notes, prior Surface QA output, etc.). If
   substantive checks require a cross-reference document the user has
   not provided, pause and request it instead of guessing.

If the file is not .docx, ask for a .docx version. The tracked-changes
helper only operates on OOXML.

## How the review is organized

Apply the scope from Appendix B exactly. Use the numbering below in the
summary because it mirrors the appendix and keeps reviewer output
consistent across cases.

### Part A: Substantive and analytical review

1. Internal consistency across sections.
2. Evidentiary support for conclusions and opinions.
3. Citation adequacy and accuracy.
4. Analytical language review (TSA, LMS, earning capacity).
5. Completeness of codes and data (SOC, DOT, O*NET, wage sources for
   VE; categories, frequencies, durations for LCP).
6. Cross-reference between work restrictions, functional limitations,
   diagnoses cited in vocational or LCP recommendations and what the
   medical summary section actually says.
7. Methodology review for clarity and defensibility.
8. Escalation assessment: material inconsistencies, methodological
   concerns, high-risk defensibility problems, anything that needs
   senior judgment.

### Part B: Mechanical review (secondary)

9. Spelling, grammar, punctuation.
10. Date standardization to "Month Day, Year" when the intended date is
    clear.
11. Placeholder and carryover text.
12. Name, date, and label consistency.

### What to edit vs. what to flag

This is the most important rule for this tier. Per the manual:

- **Edit directly (with tracked changes):** mechanical issues only.
  Spelling, grammar, punctuation, dates, placeholders, name/date/label
  consistency. These are Part B items.
- **Flag with a comment, do not edit:** any substantive concern.
  Internal consistency problems, unsupported conclusions, missing or
  misattributed citations, code mismatches, methodology issues,
  cross-reference failures, anything in Part A.

The reasoning is that experts own the substance. A reviewer who edits
a substantive issue, even when the fix seems obvious, is making an
unauthorized change. A flag preserves the expert's authority to decide
how to resolve the concern.

When unsure whether to edit or flag, flag. The cost of an
over-flagged issue is one extra comment for the expert to read; the
cost of an unauthorized substantive edit can be a defensibility
problem.

## Optional report-type focus

When the report type is known, read
`references/report_type_review_focus.md` for the substantive checks
most likely to be productive in that report type. The cross-cutting
flag list at the end of that file applies to every report type.

## Procedure

### Phase 1: Read for orientation

Read the report end to end with the scope categories in mind. Build a
working set of anchors:

- Evaluee name, DOB, DOI, occupation, residence, income basis.
- The work restrictions and functional limitations stated in the
  medical summary section (if present).
- The list of opinions or conclusions the report draws.
- The methodology paragraph or paragraphs.
- The locations where citations are concentrated.

These anchors are what every cross-reference and consistency check
depends on. If the report does not have a medical summary or comparable
foundation section and the case type calls for one, that is itself a
flag.

### Phase 2: Substantive pass (Part A)

Work through the eight Part A categories. For each finding, decide:

- **Comment** anchored to the specific sentence or table cell where
  the issue lives. Use a unique nearby phrase as `context` so the
  helper anchors to the right occurrence. Comment text should describe
  the issue, why it matters for defensibility, and what the expert
  might do about it (without editing the text yourself).
- **Escalate** in addition to commenting if the issue meets any of the
  manual's escalation triggers: material inconsistency affecting
  conclusions, methodological concern, high-risk defensibility
  problem, repeated unresolved issue, or disagreement between
  reviewers and the expert. Escalation items appear both as comments
  in the document and as a separate section in the chat summary.

### Phase 3: Mechanical pass (Part B)

Work through Parts B mechanical issues and stage them as edits. These
become tracked-change insertions and deletions in the output file.

### Phase 4: Apply edits and produce output

Use the bundled helper at `scripts/apply_tracked_changes.py`. Build an
`edits.json` like this:

```json
{
  "edits": [
    {"find": "Janurary 4, 2026", "replace": "January 4, 2026"},
    {"find": "[INSERT EVALUEE NAME]", "replace": "John Doe"}
  ],
  "comments": [
    {"find": "the plaintiff retains the residual functional capacity for sedentary work",
     "comment": "The medical summary on page 4 lists a 10-pound lifting restriction and no prolonged sitting. The sedentary RFC adopted here may not be supported by those restrictions. Please clarify the basis or reconcile with the medical summary.",
     "context": "Vocational Conclusions"},
    {"find": "SOC 41-9099",
     "comment": "SOC 41-9099 is the residual code for sales workers, all other. The narrative describes a position closer to SOC 43-4051 (Customer Service Representatives). Please confirm the SOC selection.",
     "context": "Transferable Skills Analysis"},
    {"find": "discount rate of 4.0%",
     "comment": "Discount rate citation is missing. Please add the SPF release used and the date pulled.",
     "context": "Economic Assumptions"}
  ]
}
```

Then run:

```bash
python scripts/apply_tracked_changes.py \
  --input "<path to source report>.docx" \
  --output "<path to output>_ContentQA.docx" \
  --edits edits.json \
  --author "KWVRS Content QA"
```

The helper writes mechanical edits as proper OOXML revisions
(`<w:ins>` / `<w:del>`) and writes flags as Word comments anchored at
the exact text. The reviewer can Accept or Reject each tracked change
and reply to each comment in Word.

If `python-docx` or `lxml` is missing, install with
`pip install --break-system-packages python-docx lxml`. The helper
itself only depends on `lxml`.

### Phase 5: Write the summary

Return a summary in the structure Appendix B specifies. Use these
exact section headings:

```
# Content QA Summary, [report identifier]

## Edits Applied
### Spelling and grammar
- ...

### Dates
- ...

### Placeholders
- ...

### Name/date/label consistency
- ...

## Substantive Items Flagged for Expert Review
### Internal consistency
- [Section]: [issue]. [Why it matters for defensibility.]

### Evidentiary support
- ...

### Citation adequacy
- ...

### Analytical language
- ...

### Codes and data completeness
- ...

### Cross-reference (medical summary alignment)
- ...

### Methodology
- ...

## Items Recommended for Escalation
- [Section]: [issue]. [Brief justification, the manual's trigger that
  applies: material inconsistency affecting conclusions; methodological
  concern; high-risk defensibility problem; senior judgment required.]
```

If a section has no findings, omit it rather than printing "none".
The tone is neutral and objective. Do not use em dashes; use commas
or hyphens. Cite the section name in each finding so the expert can
locate it without searching.

## Deliverables to the user

Produce two outputs:

1. The QA'd .docx (filename suffix `_ContentQA.docx`), saved to the
   workspace folder so the user can open it.
2. The summary above as a chat message. If the user wants a file copy,
   also save it as a .md file alongside the .docx.

Per the Cowork file-handling rules, save the .docx to the user's
outputs folder and share a `computer://` link so they can open it.

## Boundary reminders

- Content QA reviewers assess, they do not rewrite. Substantive
  concerns are flagged and routed back to the expert. Even if a
  rewrite would be obvious, leave it to the expert.
- The expert remains accountable for the final report. The reviewer's
  job is to surface what the expert should look at, not to make those
  decisions for them.
- The escalation section exists for a reason. Use it when the manual's
  triggers are met. An issue worth escalating is also worth a comment
  in the document so the expert sees it in context.
- AI is required before human QA, not a substitute for it. This skill
  is the AI pre-pass for Tier 2 (or the expert's pre-submission
  check). The human Tier 2 reviewer (per the manual: Lauren Wolstein,
  Jesse Wolstein, Paul Bourgeois for LCPs; Matt Putts, John Halpin,
  Daniel Wolstein, Kristina Fredericksen for VE; assistant researchers
  and additional support as needed) still completes their human pass
  using the corrected file and summary.

## Compatibility

- Requires Python 3.9+ with `lxml` available in the workspace shell.
- Operates on .docx (OOXML). Other formats need conversion first.
- Reads the report; cross-reference checks may benefit from also
  reading prior Surface QA output, the medical summary, the VE report
  (when reviewing an LCP or damages report), or interview notes.
