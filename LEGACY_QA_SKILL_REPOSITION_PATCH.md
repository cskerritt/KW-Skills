# Reposition Patch: ve-qa, lcp-qa, econ-qa

The audit found that `ve-qa`, `lcp-qa`, and `econ-qa` predate the
March 30 manual's two-tier model. They mix Tier 1 mechanical work and
Tier 2 substantive work in a single pass, which means a reviewer who
asks "QA the VE report" gets routed away from the manual's required
Surface QA -> Content QA sequence.

The fix is not to delete them. They still have value for out-of-pipeline
work (external rebuttals, ad-hoc author self-checks, quick reviews of
material the firm did not produce). The fix is to reposition them in
their `description` frontmatter so the trigger language no longer
competes with the tier skills for in-pipeline work.

Apply the patches below to the corresponding `SKILL.md` files. The body
of each skill stays as-is; only the frontmatter description changes.

---

## ve-qa SKILL.md description (proposed)

```yaml
description: >-
  Single-pass QA review for Vocational Expert (.docx) reports OUTSIDE
  the formal KWVRS QA pipeline. Use only for: (a) external VE rebuttals
  authored by opposing counsel's expert, (b) quick author self-check
  before running the formal pipeline, or (c) review of VE work product
  not produced by KWVRS. For in-pipeline KWVRS VE reports, do NOT use
  this skill: instead use kwvrs-surface-qa (Tier 1, Step 6) followed by
  kwvrs-content-qa (Tier 2, Step 7), or kwvrs-qa-orchestrator to run
  both. Mixes mechanical and substantive review in one pass which is
  faster but does not satisfy the manual's tier separation requirement.
  Trigger ONLY when the user explicitly says "single-pass," "external
  rebuttal," "quick review," "ad-hoc QA," or names a non-KWVRS report.
```

## lcp-qa SKILL.md description (proposed)

```yaml
description: >-
  Single-pass QA review for Life Care Plan (.docx) reports OUTSIDE the
  formal KWVRS QA pipeline. Use only for: (a) external LCP rebuttals
  authored by opposing counsel's expert, (b) quick author self-check
  before running the formal pipeline, or (c) review of LCP work product
  not produced by KWVRS. For in-pipeline KWVRS LCP reports, do NOT use
  this skill: instead use kwvrs-surface-qa (Tier 1, Step 6) followed by
  kwvrs-content-qa (Tier 2, Step 7), or kwvrs-qa-orchestrator to run
  both. Mixes mechanical and substantive review in one pass which is
  faster but does not satisfy the manual's tier separation requirement.
  Trigger ONLY when the user explicitly says "single-pass," "external
  rebuttal," "quick review," "ad-hoc QA," or names a non-KWVRS report.
```

## econ-qa SKILL.md description (proposed)

```yaml
description: >-
  Single-pass QA review for Economic Damages (.docx) reports OUTSIDE
  the formal KWVRS QA pipeline. Use only for: (a) external ECON
  rebuttals authored by opposing counsel's expert, (b) quick author
  self-check before running the formal pipeline, or (c) review of ECON
  work product not produced by KWVRS. For in-pipeline KWVRS ECON
  reports, do NOT use this skill: instead use kwvrs-surface-qa
  (Tier 1, Step 6) followed by kwvrs-content-qa (Tier 2, Step 7), or
  kwvrs-qa-orchestrator to run both. Mixes editorial, arithmetic, and
  citation review in one pass which is faster but does not satisfy the
  manual's tier separation requirement. Trigger ONLY when the user
  explicitly says "single-pass," "external rebuttal," "quick review,"
  "ad-hoc QA," or names a non-KWVRS report.
```

---

## How to apply

These three skills live in the firm's installed skills directory, not in
this workspace folder. Apply the description block above to whichever
copy is the firm's source of truth. Replace ONLY the `description:`
block in each SKILL.md frontmatter; the body of each skill (Allowable
Edits, Procedure, Output, etc.) does not need to change.

After updating, rebuild the `.skill` zip if the firm distributes these
as bundled skill files.

## Why this works

Cowork routes a user request to a skill primarily on the description's
trigger phrases. The original descriptions for ve-qa, lcp-qa, and
econ-qa contain phrases like "QA the VE report," "review the VE,"
"check the life care plan," and "edit the econ report" with no
qualifier. Those phrases are also natural ways to ask for in-pipeline
work, so a reviewer using a routine phrasing can land on the wrong
skill.

The repositioned descriptions:

1. State explicitly that the skill is for OUT-OF-PIPELINE use.
2. Name the in-pipeline alternatives (kwvrs-surface-qa,
   kwvrs-content-qa, kwvrs-qa-orchestrator).
3. Restrict the trigger phrases to qualifiers that signal the user is
   doing ad-hoc work ("single-pass," "external rebuttal," "quick
   review," "ad-hoc QA") or is reviewing non-KWVRS material.

This preserves the skills for the cases they were built for while
making sure the manual's tier model wins for in-pipeline work.
