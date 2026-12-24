# Command-line interface

The CLI is installed as \`genebank-quality\`.

## Validate

\`\`\`bash
genebank-quality validate FILE.csv [--profile generic|mcpd] [--format text|json|csv|html] [-o OUTPUT]
\`\`\`

Exit codes:

- \`0\`: validation completed with no error-severity issues
- \`1\`: validation completed and at least one error-severity issue was found

Warnings do not cause exit code 1.

## Coverage

\`\`\`bash
genebank-quality coverage FILE.csv [-o coverage.json]
\`\`\`

This produces a transparent percentage of populated fields over the configured field set. It is intentionally not the Genesys PDCI.

## Join check

\`\`\`bash
genebank-quality join-check \
  --left LEFT.csv \
  --right RIGHT.csv \
  --left-key accession_id \
  --right-key accession_id \
  --join-type inner
\`\`\`

A high-risk many-to-many join returns exit code \`2\`, making the command suitable for data-pipeline quality gates.

## Fingerprint

\`\`\`bash
genebank-quality fingerprint FILE.csv
\`\`\`

Returns the SHA-256 fingerprint of the exact file bytes.

## Audit bundle

\`\`\`bash
genebank-quality audit FILE.csv --profile mcpd -o audit.zip
\`\`\`

The ZIP contains a provenance manifest, validation results in JSON and CSV, an HTML report, and MCPD coverage when applicable. The raw source dataset is not embedded.

## HTML reports

\`\`\`bash
genebank-quality validate FILE.csv --profile mcpd --format html -o report.html
\`\`\`

HTML output is self-contained and requires no JavaScript or external assets.

## File safety (0.4)

File reports are staged in the destination directory and published only on
successful generation. A validation finding is not a generation failure:
completed reports with error findings are still written. Input/output aliasing
(including hard links and symlinks) is rejected. Malformed CSV, invalid profile
configuration, and common file errors return exit code 64. Streaming stdout
cannot be rolled back; consumers should require the final JSONL summary.

CSV rows must have exactly the header's number of fields; quoted multiline
fields are supported. For uncertain delimiter detection, specify the delimiter.
CSV reports prefix formula-like text with an apostrophe for spreadsheet safety;
use JSON for unmodified issue values.
