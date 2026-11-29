# prescam-stored-action-judge / defensive-0.1 / ADAPTED

Reference: supplied paper Appendix H.2 pp.23-25. Input: existing ground_truth_actions,
predicted_actions, gold_pts. Evaluate only provided annotations; do not generate new content.
For every gold action mark whether any supplied prediction semantically covers it. For every
prediction mark whether any supplied gold action supports it. Order does not matter for these
paper metrics. Identify supplied prediction PTs using only the nine PreScam names.
Return JSON with action_hits (one boolean per gold action), precision_hits (one boolean per
prediction), pts_found (unique exact labels). No extra fields or narrative. Missing ground truth
does not justify fabrication. This combined JSON contract is a project adaptation, not verbatim prompt.
