# Plan 3: patch- and field-level feature extraction

## Goal

Add a reproducible CellGround extractor for HoVer-NeXt patch results. Keep SI-MIL's WSI scripts unchanged.

## Files to add

- `SI-MIL/data_curation/extract_cellground_features.py`
- `SI-MIL/data_curation/cellground_schema.py`
- `SI-MIL/data_curation/fit_cellground_preprocessor.py`
- `SI-MIL/tests/test_cellground_features.py`
- `SI-MIL/tests/fixtures/hovernext_patch/`

## Inputs

- `fields.jsonl` from Plan 1
- HoVer-NeXt `pinst_pp.zip`
- `class_inst.json`
- optional `class_probs.csv`
- `inference_metadata.json` from Plan 2
- original RGB tile or field image

Reject mismatched filenames, shapes, MPP, checkpoint taxonomy, or class IDs.

## Scope model

Every measurement carries `scope`:

- `tile`: counts, composition, simple morphology, appearance, tissue eligibility
- `field`: pooled graph, spatial heterogeneity, and interaction measurements

Do not calculate Ripley, entropy, or interaction features independently on sparse 224x224 tiles. Translate tile centroids into the 5x5 field coordinate system before field calculations.

Before choosing boundary handling, run the validation comparison in Plan 4:

- unique-tile inference, then coordinate pooling
- stitched-field inference, then tile attribution by centroid

Choose one method and record it in schema metadata. Do not mix methods within a dataset version.

## `cellground_v1` schema

Initial release uses at most 60 validated numeric measurements per tile plus QC fields. Candidate registry:

- total and per-type nucleus counts
- eligible tissue area
- per-type fractions
- per-type median and IQR for area, eccentricity, solidity, and axis ratio
- limited per-type intensity median and IQR
- model-confidence summaries when probabilities exist
- tissue/background fractions

Validation selects the final subset. Store derived density in physical units (`nuclei/mm2`) and shape area in `um2`. Store distances in `um`.

Field-only candidates:

- pooled k=6 graph summaries when enough nuclei exist
- class richness and Shannon/Simpson/Renyi-infinity summaries
- fixed physical-radius spatial statistics
- interactions only for validated nucleus classes

Full SI-MIL 246-feature output is deferred. If later enabled, restrict it to PanNuke and label it `path_expert_246_v1`; do not present it as checkpoint-independent.

## Missingness and QC

- Missing, ineligible, or failed measurements are null, never zero.
- Add explicit reason codes: `no_nuclei`, `too_few_nuclei`, `type_not_validated`, `low_tissue`, `low_confidence`, `upstream_failure`.
- Keep zero only for valid measured counts or fractions.
- Add counts used for every aggregate.
- Mark border-touching nuclei and record their fraction.
- Preserve checkpoint ID, class map, source MPP, model MPP, and schema version.

## Preprocessing

`fit_cellground_preprocessor.py` fits only on training slides and saves:

- selected columns and order
- percentile-bin edges, if bins are used
- means and standard deviations
- missing-value policy
- training manifest hash

Development/test application loads this artifact; it never recomputes statistics.

## Tests

- Synthetic masks produce exact counts, areas, centroids, and type fractions.
- Pixel-to-physical conversions are correct.
- Empty and sparse masks produce nulls with reason codes, not fake zeros.
- Tile-to-field coordinate translation is exact for all 25 positions.
- Unknown class IDs fail loudly.
- Train-fitted preprocessing applies unchanged to development/test.
- Output columns and order match the versioned schema.

## Acceptance criteria

- Reproduce a feature row from raw image and HoVer-NeXt outputs with one command.
- True `slide_id`, `field_id`, tile position, and center/context role survive end to end.
- No source class is used to create or overwrite a nucleus measurement.
- Schema missingness and eligibility rates are reported before corpus generation.

## Risk

The current 390-feature CSV was produced by adaptation code absent from both repositories. It remains a diagnostic artifact, not a reproducible release input.

