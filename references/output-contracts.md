# Output contracts

Use the smallest contract that fits the request. Keep IDs stable across iterations.

## Manuscript revision

| ID | Location | Original text | Revised text | Reason | Evidence affected | Status |
|---|---|---|---|---|---|---|

Use a section heading plus a paragraph, sentence, label, or unique text anchor. Record deletions and moves in the same ledger. If wording changes the strength or scope of a claim, cite the supporting evidence or record the unresolved item as `AUTHOR_INPUT_NEEDED`.

### Format-specific delivery

- **Word, sentence-level redline:** save a complete revised copy. In the requested scope, color the actual added or revised sentences only. Preserve the original formatting and existing annotations elsewhere. When reasons are requested, anchor a Word comment to the corresponding revision. Keep removed text in the revision ledger when a comparison is requested. Use tracked changes when the user asks for accept/reject controls.
- **LaTeX replacement:** give the file or section, a unique anchor, and matching `before` and `after` LaTeX blocks plus the reason. Keep commands, labels, citations, and equation references usable. Give the requested replacement blocks for a local edit. Compile the revised manuscript when the complete project and toolchain are available.
- **Verification:** compare the saved revision to the source and check that every new red span or comment corresponds to a real edit at that location. Inspect Word markup for comment anchors and numbering, fields, equations, and citations affected by the edit. Render and inspect the requested Word deliverable when tooling permits. Apply the peer-review contract to the revised manuscript when a simulated RSS or other venue review is requested.

End with `Preserved facts`, `Unresolved contradictions`, and `Verification performed`.

## Claim-evidence matrix

| Claim ID | Claim | Evidence IDs | Citation IDs | Figure/table IDs | Scope/limitation | Status |
|---|---|---|---|---|---|---|

Status is `SUPPORTED`, `PARTIAL`, `UNSUPPORTED`, or `CONTRADICTED`.

For a full draft or a contribution audit, add the method section and record these details for each material claim where applicable:

- **Comparison or assumptions:** the named baseline, fixed conditions, changed factor, or assumptions of a theorem.
- **Statistical unit and result:** the independent unit, repetitions and aggregation when relevant, and the result with uncertainty when available. For theory, record the bound or established property under its assumptions.
- **Evidence location and scope:** the exact figure, table, result, or theorem supporting the claim and the tested or proved boundary.

Use the same claim IDs before drafting and before finalization to reconcile the title, abstract, introduction contributions, method, evidence, and conclusion. Keep unresolved facts in the author-input list and scope the prose to the verified evidence.

## Literature review

| Source ID | Verified metadata | Method/data | Main finding | Limitation | Citation role | Supports gap? |
|---|---|---|---|---|---|---|

Separate discovered sources from author-supplied sources. Include the search date and databases when a search was performed.

## Peer-review report

1. Scope and evidence inspected.
2. One-paragraph contribution summary.
3. Fatal/validity issues.
4. Major evidence and reproducibility issues.
5. Minor presentation issues.
6. Claim-evidence inconsistencies.
7. Required author inputs.
8. Verdict with confidence and limitations.

Do not simulate multiple independent reviewers by merely paraphrasing the same critique. Distinguish perspectives or provide one consolidated review.

## Reviewer response

| Comment ID | Reviewer comment | Triage | Response | Manuscript change | Exact location | Verified in revision? |
|---|---|---|---|---|---|---|

Triage: `EXPERIMENT`, `ANALYSIS`, `CLARIFICATION`, `EDITORIAL`, or `REASONED_DISAGREEMENT`.

## Submission package

Deliver title, abstract, highlights, cover letter, declarations, and checklist only from manuscript-supported facts. Reconcile repeated claims and numbers across all artifacts.

Final status:

- `READY`: critical gates pass.
- `READY_WITH_WARNINGS`: no critical blocker, but named warnings remain.
- `NOT_READY`: at least one critical blocker remains.

