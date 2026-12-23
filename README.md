# Genebank Data Quality Toolkit

[![tests](https://github.com/oclinton-mmk/genebank-data-quality-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/oclinton-mmk/genebank-data-quality-toolkit/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![MCPD](https://img.shields.io/badge/MCPD-v2.1-6b7280)

**Audit genebank data before it becomes a broken import, a misleading dashboard, or a multiplied join.**

Genebank Data Quality Toolkit is an open-source Python and SQL toolkit for validating, profiling, and safely linking plant genetic resources data. It is designed for accession, passport, inventory, and research-data workflows where identifiers, completeness, and relational integrity matter.

The project deliberately separates three questions that are often mixed together:

1. **Is the data mechanically valid?**
2. **How complete is the documentation?**
3. **Will joining two datasets change the intended cardinality?**

That separation makes quality checks easier to explain, review, test, and reproduce.

## Highlights

- Generic accession and inventory validation
- MCPD v2.1-oriented validation profile
- Genesys minimum-publication checks for \`INSTCODE\`, \`ACCENUMB\`, and \`GENUS\`
- Duplicate accession and PUID/DOI detection
- MCPD-style date, coordinate, country-code, and taxonomic-case checks
- Transparent 0–100 field-coverage metric
- Explicit warning that coverage is **not** the Genesys PDCI
- Cardinality-safe join diagnostics
- Predicted output row counts before an inner or left join
- Many-to-many key detection and risk classification
- CLI output as text, JSON, CSV, or a self-contained HTML report
- SQL quality-control queries
- Synthetic datasets and tests
- GitHub Actions CI across supported Python versions

## Install

Clone the repository:

\`\`\`bash
git clone https://github.com/oclinton-mmk/genebank-data-quality-toolkit.git
cd genebank-data-quality-toolkit
python -m pip install -e .
\`\`\`

For development:

\`\`\`bash
python -m pip install -e .[dev]
pytest
\`\`\`

## Command line

After installation:

\`\`\`bash
genebank-quality --help
\`\`\`

### Validate generic accession/inventory data

\`\`\`bash
genebank-quality validate examples/synthetic_accessions.csv
\`\`\`

### Validate an MCPD-style file

\`\`\`bash
genebank-quality validate examples/mcpd_accessions.csv --profile mcpd
\`\`\`

Write a self-contained HTML report:

\`\`\`bash
genebank-quality validate examples/mcpd_accessions.csv \
  --profile mcpd \
  --format html \
  --output report.html
\`\`\`

### Measure field coverage

\`\`\`bash
genebank-quality coverage examples/mcpd_accessions.csv
\`\`\`

The coverage score is intentionally simple and inspectable. It is **not PDCI**. Genesys PDCI is a conditional 0–10 completeness index with its own weighting logic.

### Check a join before performing it

\`\`\`bash
genebank-quality join-check \
  --left examples/join_left.csv \
  --right examples/join_right.csv \
  --left-key accession_id \
  --right-key accession_id \
  --join-type left
\`\`\`

The join checker reports duplicate keys on each side, many-to-many keys, predicted output rows, row delta relative to the left table, cardinality, and a risk level.

### Create a provenance-aware audit bundle

```bash
genebank-quality audit examples/mcpd_accessions.csv \
  --profile mcpd \
  --output mcpd-audit.zip
```

The ZIP contains a source SHA-256 fingerprint, manifest, issue JSON/CSV, HTML report, and MCPD coverage summary. The raw source dataset is deliberately excluded.

Fingerprint a file without creating a bundle:

```bash
genebank-quality fingerprint examples/mcpd_accessions.csv
```

## Python API

\`\`\`python
from genebank_quality import validate_mcpd_records

records = [
    {
        "INSTCODE": "CIV999",
        "ACCENUMB": "SYN-0001",
        "GENUS": "Oryza",
        "SPECIES": "glaberrima",
        "ORIGCTY": "CIV",
    }
]

issues = validate_mcpd_records(records)
for issue in issues:
    print(issue)
\`\`\`

Join safety:

\`\`\`python
from genebank_quality import analyze_key_join

report = analyze_key_join(
    ["A", "A", "B"],
    ["A", "A", "A", "C"],
    join_type="inner",
)

print(report.cardinality)            # many-to-many
print(report.predicted_output_rows)  # 6
print(report.risk)                   # high
\`\`\`

## Standards position

The MCPD profile is based on FAO/Bioversity Multi-Crop Passport Descriptors v2.1 and current Genesys preparation guidance.

Authoritative references:

- FAO/Bioversity MCPD v2.1: https://www.fao.org/plant-treaty/news/news-detail/Updated-version-of-the-Multi-Crop-Passport-Descriptors/
- Genesys MCPD guidance: https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/mcpd-2.1/
- Genesys minimum requirements: https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/minimum-requirements/
- Genesys PDCI documentation: https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/pdci/
- FAO GLIS DOI service: https://glis.fao.org/

This repository does **not** claim to replace the official Genesys Validator, live FAO WIEWS code validation, taxonomic authorities, DOI registries, or institutional SOPs.

## Data-safety position

No confidential operational data is required to use or contribute to this project. Bundled examples are synthetic.

Do not submit:

- credentials or connection strings
- private genebank exports
- personally identifiable information
- sensitive collecting-site information
- institution-restricted datasets

See [SECURITY.md](SECURITY.md).

## Repository map

\`\`\`text
src/genebank_quality/
  validators.py        generic record validation
  mcpd.py              MCPD-oriented checks
  coverage.py          transparent completeness metrics
  join_safety.py       cardinality diagnostics
  reporting.py         JSON/CSV/HTML output
  cli.py               command-line interface

sql/                    reusable SQL checks
examples/               synthetic runnable datasets
tests/                  automated unit tests
docs/                   technical documentation
.github/                CI and contribution templates
\`\`\`

## Project philosophy

The toolkit favors checks that can answer:

> What rule fired, on which row, on which field, at what severity, and why?

It avoids black-box quality scores when an explicit rule is more useful. Where a standard or external registry is authoritative, the toolkit documents that boundary instead of pretending local heuristics are definitive.

## Roadmap

See [ROADMAP.md](ROADMAP.md). Planned areas include richer MCPD controlled-vocabulary checks, optional registry-backed validation, reproducible audit bundles, and deeper database-level profiling.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Small, reviewable pull requests with synthetic tests are preferred.

## Citation

See [CITATION.cff](CITATION.cff).

## License

MIT. See [LICENSE](LICENSE).
