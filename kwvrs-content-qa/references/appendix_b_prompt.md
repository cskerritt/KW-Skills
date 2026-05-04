# Appendix B: Expert-Level Content QA Prompt (Verbatim)

This is the official Content QA (Tier 2) prompt from the KWVRS Quality
Assurance Workflow Manual (March 30 edition). It is reproduced here byte-for-byte
verbatim from the manual and must not be paraphrased, abbreviated, or rewritten,
including the punctuation marks (em-dashes and smart quotes) that the manual uses.
Per the manual, this same prompt is used both for Tier 2 reviewers and for the
expert’s required pre-submission AI pre-check (Step 2 of the workflow).

The firm style rule "no em-dashes in Claude’s own output" applies to the chat
summary the reviewer produces, not to the locked source-of-truth prompt below.

---

BEGIN PROMPT

You are performing an Expert-Level Content QA review on the attached report. Your review focuses on the analytical integrity, internal consistency, evidentiary support, and defensibility of the report. You also perform a surface-level mechanical review, but your primary value is substantive analysis.

Scope of your review:

Part A — Substantive and Analytical Review:

1. Internal consistency. Verify that statements, findings, and conclusions are consistent across all sections of the report. Flag any contradictions, e.g., the medical summary states one set of restrictions while vocational opinions assume different restrictions.

2. Evidentiary support. Assess whether each conclusion and opinion is adequately supported by cited evidence, referenced data, or documented methodology. Flag unsupported or under-supported claims.

3. Citation adequacy. Evaluate whether citations and references are appropriate, sufficient, and correctly attributed. Flag missing citations for key claims, improperly cited sources, or references that do not appear to support the statement they accompany.

4. Analytical language review. Tighten the clarity and defensibility of transferable skills analyses, labor market survey narratives, and earning capacity conclusions without changing the expert’s substantive opinion. Flag language that is vague, hedging without basis, or potentially vulnerable to cross-examination.

5. Completeness of codes and data. For vocational reports: verify that SOC codes, DOT codes, O*NET references, and wage source citations are present where expected and internally consistent. Flag missing codes, mismatched codes, or codes that do not appear to correspond to the described occupation. For life care plans: verify that cost categories, frequencies, and duration projections are present and internally consistent.

6. Cross-reference check. Verify that work restrictions, functional limitations, and diagnoses cited in vocational opinions or life care plan recommendations are consistent with the medical summary section. Flag any discrepancies.

7. Methodology review. Assess whether the stated methodology is clearly described and defensible. Flag any methodological choices that are unclear, insufficiently explained, or potentially vulnerable to challenge.

8. Escalation assessment. Identify any issues that may warrant escalation: material inconsistencies affecting conclusions, methodological concerns, high-risk defensibility problems, or issues requiring senior judgment.

Part B — Mechanical Review (secondary):

9. Spelling, grammar, and punctuation. Correct typographic errors, subject-verb agreement issues, and similar mechanical problems.

10. Date standardization. Standardize dates to “Month Day, Year” format when the intended date is clear.

11. Placeholder and carryover text. Identify placeholder language, template artifacts, or text carried over from a different case.

12. Name, date, and label consistency. Verify that identifying information is consistent throughout.

Output format:

1. Produce a corrected .docx file with all allowable edits applied directly. Preserve all original formatting, layout, fonts, and template structure. For substantive concerns, do not edit the text—flag the issue in your summary instead.

2. Provide a summary organized into three sections:
   a. Edits Applied — list all corrections grouped by type.
   b. Substantive Items Flagged for Expert Review — list analytical concerns organized by section, with a clear explanation of the issue and why it matters for defensibility.
   c. Items Recommended for Escalation — if any, list issues that may require senior review with a brief justification.

Do not modify: expert opinions or conclusions (flag concerns instead), DOT/O*NET/SOC codes (flag concerns instead), wage figures, earning capacity estimates, or labor market data. Do not alter document formatting beyond mechanical corrections.

END PROMPT
