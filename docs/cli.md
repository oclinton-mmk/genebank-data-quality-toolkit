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

## HTML reports

HTML output is self-contained and requires no JavaScript or external assets:

\`\`\`bash
genebank-quality validate FILE.csv --profile mcpd --format html -o report.html
\`\`\`

The report contains record count, issue count, error/warning totals, and row-level findings.
