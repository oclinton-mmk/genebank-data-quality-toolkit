# Validation rules

Rules are classified as **error**, **warning**, or **information**.

- `accession_number` required: error when empty.
- `species` missing: warning because material may await identification.
- `doi_format`: warning when a supplied DOI does not normalize to a value beginning with `10.`.
- `negative_quantity` / `not_numeric`: quantity errors.
- `out_of_range` / `not_numeric`: viability must be numeric and between 0 and 100.
- `availability_quantity_conflict`: warning when a record is available but quantity is not positive.
- `duplicate_accession_number` / `duplicate_doi`: error on every row sharing the normalized identifier.

These are generic quality-control rules. Institution-specific thresholds and authoritative requirements should be implemented separately and documented with provenance.
