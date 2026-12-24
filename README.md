# Genebank Data Quality Toolkit

[![tests](https://github.com/oclinton-mmk/genebank-data-quality-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/oclinton-mmk/genebank-data-quality-toolkit/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![MCPD](https://img.shields.io/badge/MCPD-v2.1-6b7280)

**Auditable validation, completeness checks, provenance, and join safety for genebank data.**

This project provides dependency-light Python and SQL tools for accession, passport, inventory, and research-data workflows. It is designed around a simple rule: every finding should be explainable in terms of **what rule fired, on which row, on which field, at what severity, and why**.

The toolkit separates four concerns that are often mixed together:

1. **Validity** — is a field mechanically or logically acceptable?
2. **Completeness** — how much relevant information is populated?
3. **Relational integrity** — will a join multiply rows unexpectedly?
4. **Provenance** — which exact file, profile, rule, and standard produced a finding?

## Highlights

- generic accession and inventory validation
- MCPD v2.1-oriented validation profile
- Genesys minimum-publication checks for `INSTCODE`, `ACCENUMB`, and `GENUS`
- duplicate accession and PUID/DOI detection
- MCPD-style date, coordinate, country-code, taxonomic-case, and controlled-vocabulary checks
- transparent field-coverage metrics that are explicitly **not PDCI**
- cardinality-safe join diagnostics with predicted output row counts
- provenance-aware audit ZIPs with SHA-256 source fingerprints
- custom JSON validation profiles without changing package code
- machine-readable rule catalogue with authority and source metadata
- defensive CSV parsing with delimiter detection and header validation
- disk-backed streaming validation for large collections
- JSONL output for incremental downstream processing
- SARIF 2.1.0 output for standard analysis pipelines
- privacy-conscious version-to-version dataset diffing
- SQL quality-control examples
- synthetic example datasets
- reproducible streaming benchmark harness
- composite-key join forecasts, including missing-key and row multiplication diagnostics
- atomic report publication and input-file overwrite protection
- strict CSV parsing and finite-number validation
- GitHub Actions CI across multiple Python versions

## Install

```bash
git clone https://github.com/oclinton-mmk/genebank-data-quality-toolkit.git
cd genebank-data-quality-toolkit
python -m pip install -e .
```

For development:

```bash
python -m pip install -e .[dev]
pytest
```

## CLI

```bash
genebank-quality --help
```

### Validate generic data

```bash
genebank-quality validate examples/synthetic_accessions.csv
```

### Validate MCPD-style data

```bash
genebank-quality validate examples/mcpd_accessions.csv --profile mcpd
```

### Validate with a custom institutional profile

```bash
genebank-quality validate examples/custom_profile_data.csv \
  --config examples/profile_strict_inventory.json
```

### Stream-validate a large file

```bash
genebank-quality stream-validate large_mcpd.csv \
  --profile mcpd \
  --output issues.jsonl
```

The streaming validator keeps row-level processing bounded in memory and uses a temporary SQLite index for dataset-level duplicate detection.

For sensitive identifiers, place the temporary index on an encrypted local volume:

```bash
genebank-quality stream-validate large_mcpd.csv \
  --profile mcpd \
  --temp-dir /path/on/encrypted-volume \
  --output issues.jsonl
```

### Create an audit bundle

```bash
genebank-quality audit examples/mcpd_accessions.csv \
  --profile mcpd \
  --output mcpd-audit.zip
```

The bundle includes a source SHA-256 fingerprint, manifest, issue JSON/CSV, HTML report, and MCPD coverage summary. The raw source dataset is deliberately excluded.

### Check a join before performing it

```bash
genebank-quality join-check \
  --left examples/join_left.csv \
  --right examples/join_right.csv \
  --left-key accession_id \
  --right-key accession_id \
  --join-type left
```

### Compare two snapshots

```bash
genebank-quality diff \
  --old snapshot_2025.csv \
  --new snapshot_2026.csv \
  --key INSTCODE \
  --key ACCENUMB \
  --ignore LASTMODIFIED \
  --output changes.json
```

Changed field values are omitted unless `--include-values` is explicitly requested.

### Emit SARIF

```bash
genebank-quality validate examples/mcpd_accessions.csv \
  --profile mcpd \
  --format sarif \
  --output findings.sarif
```

### Export the rule catalogue

```bash
genebank-quality rules
genebank-quality rules --scope mcpd -o mcpd-rules.json
```

Each rule records its scope, severity, authority, standard, reference URL, validation kind, and whether authoritative live registry verification is still required.

## Configurable profiles

The JSON profile engine supports:

- required fields
- regular-expression formatting rules
- numeric ranges
- controlled-value allow-lists
- paired-field requirements
- rule severities
- provenance metadata

A JSON Schema is included at:

```text
schemas/validation-profile.schema.json
```

The bundled example profile is intentionally synthetic and is not presented as an institutional or Genesys policy.

## Large-collection validation

`stream-validate` avoids materializing the complete collection and complete issue list in Python memory. Duplicate identifiers are indexed in a temporary local SQLite database and emitted after the row-level pass.

The streaming implementation is regression-tested against the in-memory validator to ensure equivalent findings for generic and MCPD duplicate checks.

See [docs/streaming.md](docs/streaming.md).

## Standards position

The MCPD profile follows FAO/Bioversity MCPD v2.1 and current Genesys provider guidance.

Authoritative references:

- FAO/Bioversity MCPD v2.1: https://www.fao.org/plant-treaty/news/news-detail/Updated-version-of-the-Multi-Crop-Passport-Descriptors/
- Genesys MCPD guidance: https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/mcpd-2.1/
- Genesys minimum requirements: https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/minimum-requirements/
- Genesys PDCI documentation: https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/pdci/
- FAO WIEWS: https://www.fao.org/wiews/en
- FAO GLIS DOI service: https://glis.fao.org/

The toolkit does **not** claim to replace the official Genesys Validator, WIEWS registry, DOI registries, taxonomic authorities, or institutional SOPs.

A local format check can identify a malformed `INSTCODE`; only the authoritative WIEWS registry can establish that the code is actually registered.

## Repository map

```text
src/genebank_quality/
  validators.py        generic record validation
  mcpd.py              MCPD-oriented checks
  coverage.py          transparent completeness metrics
  join_safety.py       cardinality diagnostics
  csvio.py             defensive CSV parsing
  profiles.py          configurable JSON profiles
  rules.py             machine-readable rule catalogue
  streaming.py         disk-backed large-file validation
  reporting.py         JSON/CSV/HTML output
  audit.py             provenance bundles and fingerprints
  cli.py               command-line interface

schemas/                JSON schemas
benchmarks/             reproducible performance harness
sql/                    reusable SQL checks
examples/               synthetic runnable datasets
tests/                  automated tests
docs/                   technical documentation
.github/                CI and contribution templates
```

## Benchmarking

```bash
python benchmarks/run_stream_benchmark.py --rows 100000
python benchmarks/run_stream_benchmark.py --rows 1000000 --output benchmark-1m.json
```

Benchmark output reports elapsed time, rows per second, Python-tracked peak memory, issue counts, and duplicate counts. Results are machine-dependent and should not be compared across hardware as if they were equivalent.

## Data safety

Do not submit credentials, private operational exports, personally identifiable information, sensitive collecting-site data, or institution-restricted datasets.

See [SECURITY.md](SECURITY.md).

## Roadmap

See [ROADMAP.md](ROADMAP.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Citation

See [CITATION.cff](CITATION.cff).

## License

MIT. See [LICENSE](LICENSE).
