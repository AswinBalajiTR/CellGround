# CellGround change plans

These plans cover changes required before scaling SPIDER patch/field inference.

## Decisions

- Do not map SPIDER diagnosis classes to PanNuke or Lizard nucleus classes.
- Keep source taxonomy, measured nucleus taxonomy, and classifier predictions in separate namespaces.
- Use true slide IDs and center-only source labels from `metadata.json`.
- Require explicit physical resolution for non-WSI HoVer-NeXt input.
- Build a new patch/field feature path; leave SI-MIL's legacy WSI pipeline intact.
- Treat the 246-feature PathExpert schema as deferred, PanNuke-only work. Initial delivery uses a small validated schema.

## Execution order

1. [Data contract and split repair](01-data-contract-and-splits.md)
2. [HoVer-NeXt resolution handling](02-hovernext-patch-resolution.md)
3. [Patch/field feature extraction](03-patch-field-features.md)
4. [Validation and release gates](04-validation-and-rollout.md)
5. [Project-plan corrections](05-project-plan-corrections.md)

Steps 1 and 2 may run in parallel. Step 3 depends on both. No production corpus generation starts before Step 4 passes.

## Deliverables

- Reproducible field manifest and leakage-free partitions
- Resolution-aware HoVer-NeXt output with recorded coordinate scale
- Versioned `cellground_v1` measurements with scope and QC
- Automated checks for identifiers, class IDs, scale, and missingness
- Corrected project plan matching implemented behavior

## Explicitly deferred

- Deterministic SPIDER-to-nucleus class mapping
- Original SI-MIL training or field-level MIL
- Cross-checkpoint feature pooling
- DPO, pathology-token streams, and larger VLMs
- Full 246-feature schema unless the small schema fails a controlled experiment

