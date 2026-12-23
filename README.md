# Genebank Data Quality Toolkit

Open-source Python and SQL utilities for validating, standardizing, and auditing plant genetic resources and genebank accession data.

## Why this project

Genebank data often moves between spreadsheets, databases, institutional systems, and global portals. Small inconsistencies in accession identifiers, taxonomy, inventory status, quantities, viability, persistent identifiers, or required metadata can create duplicate records, broken joins, misleading availability statistics, and difficult downstream reporting.

This toolkit provides transparent, reusable checks that can be run before data are imported, published, exchanged, or analyzed.

## Current scope

- accession identifier normalization and validation
- duplicate and persistent-identifier checks
- required-field and controlled-vocabulary validation
- seed quantity, viability, and availability consistency checks
- SQL quality-control queries for operational databases
- synthetic example data for reproducible testing
- machine-readable validation results suitable for dashboards and reports

## Principles

1. No confidential operational data. Examples use synthetic or explicitly public data.
2. Reproducible checks. A rule should be inspectable, testable, and repeatable.
3. Cardinality-safe joins. Identifier matching should not silently multiply records.
4. Standards-aware. The project is designed to complement standards such as MCPD and DOI-based workflows without claiming to replace authoritative specifications.
5. Institution-neutral. Core checks should be reusable by genebanks, national programmes, researchers, and biodiversity data teams.

## Quick start

```bash
git clone https://github.com/oclinton-mmk/genebank-data-quality-toolkit.git
cd genebank-data-quality-toolkit
python -m pip install -e .
python examples/validate_accessions.py
pytest
```

## Example

```python
from genebank_quality.validators import validate_records

records = [{
    "accession_number": "GBK-0001",
    "doi": "10.18730/EXAMPLE1",
    "species": "Oryza glaberrima",
    "quantity_g": 25.0,
    "viability_percent": 92,
    "available": True,
}]

for issue in validate_records(records):
    print(issue)
```

## Repository structure

```text
src/genebank_quality/   Python validation library
sql/                    Reusable SQL quality-control checks
examples/               Synthetic data and runnable examples
tests/                  Unit tests
docs/                   Validation rules and data dictionary
.github/workflows/       Continuous integration
```

## Status

This is an early-stage open-source project. The first release focuses on a small, auditable core of data-quality checks. Issues and contributions that improve portability across genebank systems are welcome.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please do not submit confidential, personally identifiable, or institution-restricted datasets in issues, tests, or pull requests.

## License

MIT. See [LICENSE](LICENSE).
