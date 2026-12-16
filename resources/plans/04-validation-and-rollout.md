# Plan 4: validation and rollout gates

## Goal

Prove segmentation, typing, scale, and feature stability before generating CellGround evidence or QA records.

## Gate 1: pipeline integrity

Run a small fixed fixture set and verify:

- manifest identifiers and true slide IDs survive every stage
- MPP and coordinate transforms are recorded
- class IDs agree with checkpoint taxonomy
- nulls and zeros remain distinct
- repeated runs with fixed settings produce equivalent outputs

Failure blocks all later work.

## Gate 2: resolution and boundary pilot

Use a stratified breast pilot containing all source classes. Compare:

- current direct 20x input
- resolution-corrected PanNuke input
- unique-tile inference
- stitched-field inference with centroid attribution

Review segmentation overlays without using SPIDER class labels as nucleus truth. Select scale and boundary method before feature schema freezes.

## Gate 3: nucleus-level validation

Create a pathologist-reviewed nucleus subset. Validate separately:

- detection/segmentation
- each nucleus type's precision and recall
- confidence calibration
- behavior by source slide and tissue condition

SPIDER diagnosis is allowed only for stratified sampling and subgroup reporting. It is not a nucleus label.

Decision rule:

- If segmentation passes but typing fails, release total-nucleus and type-agnostic morphology only.
- If one type has poor precision, disable measurements both for that predicted type and any interaction/composition feature depending on it.
- If neoplastic versus epithelial confusion remains high, disable all neoplastic/epithelial claims rather than dropping only one category.

Any NuCLS comparison needs an explicit, reviewed evaluation crosswalk. That crosswalk is evaluation-only and never relabels SPIDER records.

## Gate 4: feature eligibility

On repaired training data, report per feature:

- available, missing, and failed percentages
- nuclei and tissue-area eligibility distributions
- stability across repeated inference
- distribution by slide, organ, checkpoint, and source class

Freeze `cellground_v1` only after removing unstable or rarely eligible features. Prefer deletion over imputation.

## Gate 5: corpus release

Before evidence records or QA generation:

- lock manifest, checkpoint, feature schema, and preprocessing hashes
- verify evidence scope for every claim
- confirm center-only labels never describe context tiles
- audit exact numeric rendering from evidence records
- keep quarantine data out of model selection and final evaluation

## Regression sentinels

Keep the current partial run only as a failure sentinel. A corrected run must not reproduce all of these patterns:

- benign/non-neoplastic epithelial fields dominated by predicted neoplastic nuclei
- near-absence of epithelial and inflammatory predictions
- missing scale metadata
- invented sequential slide IDs

Do not require a diagnosis-to-nucleus correlation target; improvement must be established by nucleus annotations and overlay review.

## Acceptance criteria

- All five gates have versioned reports and explicit pass/fail decisions.
- Failed measurements cannot enter evidence records.
- Corpus generation can be reproduced from pinned manifest and model artifacts.
- Organ rollout starts with breast; each later organ repeats Gates 2 through 4.

## Estimated order

- Integrity fixtures: 1-2 days
- Breast scale/boundary pilot: 2-4 days plus review
- Nucleus validation: driven by annotation availability
- Feature freeze: 1-2 days after validation data exists

## Risk

NuCLS, other-organ data, and pathologist annotations are not present in this workspace. Gate 3 cannot complete from repository code alone.

