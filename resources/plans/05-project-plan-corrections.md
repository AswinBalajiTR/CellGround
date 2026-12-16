# Plan 5: correct `CellGround_Project_Plan.txt`

## Goal

Make project claims match repository behavior and the implementation plans in this directory.

## Required edits

### Classes and evidence

- State explicitly that SPIDER diagnosis classes are not mapped to nucleus classes.
- Namespace source taxonomy, measured nucleus type, and classifier prediction.
- Keep diagnosis-to-process taxonomy as pathologist-reviewed source ontology only.
- Scope every SPIDER class label to center tile; context tiles have no independent source class.

### Data foundation

- Replace planning estimates with verified counts:
  - 92,892 fields, 875 slides
  - 78,130 train before development carve-out
  - 9,690 test
  - 5,072 quarantine when tied slides are fully quarantined
- State that official partitions share 30,203 referenced image tiles.
- Require slide-level splitting; use patient grouping only if external linkage is verified.

### Checkpoints and validation

- Add Lizard `mitosis` as its seventh type.
- State that checkpoint taxonomies and derived feature schemas cannot be pooled.
- Replace "a failed category is dropped" with the dependency-aware rule from Plan 4.
- Specify nucleus-level review; field diagnosis labels do not validate nucleus typing.
- Add explicit 20x-to-checkpoint-MPP handling for patch input.

### Features and SI-MIL wording

- Change `roundness` to `solidity` in the 205-feature description.
- Change `max entropy` to `Renyi entropy at alpha=infinity (min-entropy)`.
- Move graph, Ripley, entropy, and interactions to field scope.
- Rename "field-level SI-MIL" to "SI-MIL-derived PathExpert features at field scope."
- State that original SI-MIL is slide-level, uses 5x patches plus DINO features, and is not being reused unchanged.
- Mark 246 features as deferred and PanNuke-only.
- Make `cellground_v1`, physical units, null semantics, eligibility, and QC the default.

### Model and evaluation claims

- Replace fixed `1,225 visual tokens` with a measured value from the pinned Qwen preprocessing configuration.
- Keep GPU and reviewer budgets labeled provisional until four-organ pilots finish.
- Replace `clustered by patient or slide` with `clustered by slide unless verified patient linkage is available`.
- Add the five validation gates before corpus generation.

## Verification

After editing:

- Search for any claim that source classes are nucleus truth.
- Search for six-class Lizard descriptions.
- Search for `roundness`, `max entropy`, and unqualified `field-level SI-MIL`.
- Recalculate every stated dataset total.
- Confirm schedule places resolution/nucleus validation before teacher and corpus generation.

## Acceptance criteria

- Plan contains no deterministic SPIDER-to-nucleus mapping.
- Every measurement has a stated scope and provenance.
- Counts match the pinned metadata hash.
- Optional work is clearly separated from required first release.

## Risk

Clinical taxonomy examples in the plan are not supported by these repositories. A pathologist must approve them before they become source-derived QA facts.

