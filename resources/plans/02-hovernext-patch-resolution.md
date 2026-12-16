# Plan 2: resolution-aware HoVer-NeXt patch inference

## Goal

Make PNG, JPEG, and NPY inference explicit and correct at known physical resolution. Preserve existing WSI behavior.

## Files to change

- `hovernext-opt/main.py`
- `hovernext-opt/src/inference.py`
- `hovernext-opt/src/data_utils.py`
- `hovernext-opt/src/post_process.py`
- `hovernext-opt/README.md`

## Files to add

- `hovernext-opt/tests/test_image_resolution.py`
- `hovernext-opt/tests/test_class_contract.py`

## CLI contract

Add:

```text
--input_mpp FLOAT
```

Rules:

- Required for `img` and `npy` inputs.
- Ignored for WSI inputs, which continue using slide metadata.
- PanNuke target is 0.25 MPP; Lizard target is 0.5 MPP, from existing constants.
- Reject non-positive or missing values instead of silently assuming checkpoint scale.

SPIDER invocation supplies `--input_mpp 0.5`. PanNuke therefore processes an image resampled by factor 2.

## Implementation

1. Determine checkpoint target MPP after model configuration loads.
2. Pass source and target MPP into `ImageDataset` and `NpyDataset`.
3. Resize RGB input before tiling with linear interpolation:
   - `scale_factor = input_mpp / target_mpp`
   - retain source shape, model shape, and scale factor
4. Keep instance maps and centroids in model-MPP coordinates. Do not silently transform them back.
5. Write `inference_metadata.json` beside every result with:
   - input path and content hash
   - checkpoint ID and Git revision
   - source MPP, target MPP, scale factor
   - source and model shapes
   - class ID/name map
   - TTA and post-processing parameters
6. Document that consumers must convert lengths and areas using target MPP.

Existing `--save_probabilities` remains the uncertainty export. No second nucleus-export format is needed: `pinst_pp.zip`, `class_inst.json`, `class_probs.csv`, and metadata are sufficient for the new extractor.

## Tests

- A 224x224 image at 0.5 MPP becomes 448x448 for PanNuke.
- The same image at 0.25 MPP remains 224x224.
- WSI setup remains unchanged.
- Invalid or absent image MPP fails before GPU work.
- Class IDs remain:
  - PanNuke: 1 neoplastic, 2 inflammatory, 3 connective, 4 dead, 5 epithelial
  - Lizard: 1 neutrophil, 2 epithelial-cell, 3 lymphocyte, 4 plasma-cell, 5 eosinophil, 6 connective-tissue-cell, 7 mitosis
- Output metadata records exact scale and class contract.

## Acceptance criteria

- No non-WSI run can proceed with implicit magnification.
- Feature extraction can recover physical units without guessing.
- Existing WSI commands and outputs remain compatible.
- A ten-image smoke run produces stable instance counts across repeated runs with fixed settings.

## Risk

Resampling fixes scale mismatch but does not prove nuclear typing is accurate. Validation in Plan 4 remains mandatory.

