# Changelog

## 0.4.0 — 2026-12-24

- Protect input files from report overwrite (including hard links).
- Stage file reports atomically; failed streaming validation preserves prior output.
- Reject malformed CSV, non-finite numbers, and suspicious profile definitions.
- Correct blank-key join counts and expose unmatched rows and excess multiplication.
- Support composite join keys without delimiter collisions.
- Detect missing versus empty snapshot fields and reject repeated key columns.
- Neutralize spreadsheet formula-like report cells and check audit source digest before publishing.
- Update citation metadata and add integrity regression tests.

## 0.3.0 — 2026-12-23

### Added

- configurable JSON validation profiles
- JSON Schema for profile authoring
- machine-readable rule catalogue with provenance and authority metadata
- defensive CSV delimiter detection and header validation
- disk-backed streaming validation for large files
- JSONL streaming findings
- configurable temporary index directory for sensitive identifiers
- streaming versus in-memory semantic parity tests
- reproducible streaming benchmark harness
- Python 3.13 CI coverage
- package-build CI verification
- controlled-vocabulary checks for SAMPSTAT, COLLSRC, STORAGE, MLSSTAT, and AVAILABLE
- REMARKS checks for MCPD Other codes
- placeholder-value warnings for missing MCPD data
- calendar-aware MCPD date validation
- stricter documented INSTCODE shape checking
- 10k-row streaming CI smoke benchmark
- SARIF 2.1.0 validation output with rule provenance
- dataset snapshot diffing with composite-key safety checks
- opt-in changed-value disclosure for diff reports

### Changed

- CLI now supports custom profiles and delimiter overrides
- README and documentation reorganized around validity, completeness, relational integrity, and provenance
- security guidance now documents temporary SQLite identifier indexes

## 0.2.0 — 2026-12-23

### Added

- MCPD v2.1-oriented validation profile
- Genesys minimum-publication field checks
- duplicate institute/accession and PUID checks
- field coverage reporting
- cardinality-safe join diagnostics
- CLI for validation, coverage, and join checks
- JSON, CSV, text, and HTML validation output
- provenance-aware audit ZIP bundles
- SHA-256 source-file fingerprinting

## 0.1.0 — 2026-12-23

### Added

- initial generic accession/inventory validators
- conservative accession and DOI normalization
- duplicate detection
- SQL quality-control examples
- synthetic data
- documentation and CI
