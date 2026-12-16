# Plan 1: data contract and split repair

## Goal

Create one authoritative manifest that preserves source evidence, reconstructs each 5x5 field, and prevents slide or image reuse across train, development, and test.

## Required semantics

Use separate namespaces:

- `source.class`: SPIDER label for the center tile only
- `source.process_type`: pathologist-approved ontology derived from the source class
- `measurement.nucleus_type`: checkpoint prediction for an individual nucleus
- `prediction.class`: downstream classifier output

`source.process_type` may come only from a pathologist-approved lookup keyed by `source.class`. Never populate measurement or prediction fields from source ontology fields. Shared words such as `neoplastic` do not make the fields interchangeable.

## Files to add

- `SI-MIL/data_curation/build_spider_manifest.py`
- `SI-MIL/tests/test_spider_manifest.py`
- `SI-MIL/tests/fixtures/spider_metadata_minimal.json`
- Generated, versioned artifacts outside Git:
  - `fields.jsonl`
  - `partitions.json`
  - `manifest_summary.json`

## Implementation

1. Parse `metadata.json` and validate every record has:
   - one unique center `image_name`
   - one `slide_id`, `class`, and official `split`
   - exactly 24 context entries
   - every grid position except `2_2`; center fills `2_2`
2. Write one `fields.jsonl` record per center containing:
   - stable `field_id` equal to center `image_name`
   - true `slide_id`
   - center-only source class
   - original split
   - ordered 25-tile grid with row, column, filename, and `is_center`
   - source-file SHA-256 and schema version
3. Repair partitions by slide:
   - assign a shared slide to its majority official split
   - quarantine records from that slide's minority split
   - quarantine all records from exactly tied slides
   - carve development from repaired training by deterministic slide hash
4. Assert no slide or referenced image filename occurs across train, development, and test.
5. Write counts, class distributions, slide counts, overlap checks, and tie decisions to `manifest_summary.json`.

## Expected breast counts

With all ten tied slides quarantined:

- train: 78,130 fields before development carve-out
- test: 9,690 fields
- quarantine: 5,072 fields
- total: 92,892 fields across 875 slides

Any different result fails unless input metadata hash changed.

## Tests

- Reject missing or duplicate center IDs.
- Reject malformed 5x5 grids.
- Verify shared-slide minority records enter quarantine.
- Verify tied slides are fully quarantined.
- Verify context-image reuse cannot cross retained partitions.
- Verify source class appears only on center scope.
- Verify repeated runs produce byte-identical partition assignments.

## Acceptance criteria

- No retained train/development/test slide overlap.
- No retained train/development/test image-reference overlap.
- All 92,892 records accounted for exactly once.
- All later stages consume manifest IDs rather than invented sequential slide IDs.

## Risk

Metadata contains no patient identifier. Use slide-level grouping and reporting unless independently verified patient linkage is added later.

