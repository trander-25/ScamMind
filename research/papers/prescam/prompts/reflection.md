# prescam-reflection / defensive-0.1 / ADAPTED

Reference: supplied paper Appendix F, pp.20-21. Inputs: original report, category, previous_result.
Review only against original report. Check PT Accuracy, PT Completeness, Round Granularity,
Role Separation, Chronological Order, Coverage, Stage Accuracy, Verbatim Accuracy.
Remove unsupported inferences. Never invent missing turns or future actions. Preserve exact quotes,
role separation and nullable missing fields. Do not require PTs on benign interactions.
Return a PaperStructure JSON object with the same keys as previous_result. No extra fields.
If no correction is justified, return unchanged structure. A revised output is not necessarily better.
