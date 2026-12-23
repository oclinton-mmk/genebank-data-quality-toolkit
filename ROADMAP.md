# Roadmap

## 0.3 — current hardening layer

- MCPD-oriented validation
- generic accession/inventory validation
- transparent field coverage
- cardinality-safe join diagnostics
- JSON, CSV, text, HTML, and JSONL reporting
- provenance-aware audit bundles
- SHA-256 source fingerprints
- configurable JSON validation profiles
- machine-readable rule registry with provenance
- defensive delimiter-aware CSV parsing
- disk-backed streaming duplicate detection
- streaming/in-memory parity regression tests
- reproducible benchmark harness
- Python 3.10–3.13 CI
- package build verification

## 0.4 — interoperability and registry adapters

- richer MCPD controlled-vocabulary validators
- optional live WIEWS institute-code adapter
- optional DOI resolution adapter
- optional taxonomy authority adapter
- schema mapping helpers for institutional column names
- optional Excel input/output
- optional registry-backed SARIF enrichment and upload examples

## 0.5 — scale and governance

- benchmark baselines for 10k, 100k, and 1M records
- configurable severity thresholds in CI
- signed rule/profile bundles
- rule deprecation policy and compatibility guarantees
- reproducible release artifacts
- data-quality dashboards based on aggregate outputs only

## Research track

- implement PDCI only after validating behaviour against authoritative reference cases
- evaluate accession/inventory/viability panel-data join risks
- study identifier reconciliation across historical accession-number changes
- test offline versus registry-backed validation differences

Roadmap items are proposals, not promises. New features should remain auditable, tested, standards-aware, and explicit about trust boundaries.
