# Audit bundles and provenance

A data-quality review is more useful when it can be tied back to the exact file that was checked.

The \`audit\` command creates a ZIP containing validation outputs plus a SHA-256 fingerprint of the source file:

\`\`\`bash
genebank-quality audit examples/mcpd_accessions.csv \
  --profile mcpd \
  --output mcpd-audit.zip
\`\`\`

The bundle contains:

\`\`\`text
manifest.json
issues.json
issues.csv
coverage.json
report.html
README.txt
\`\`\`

The raw source CSV is **not** included.

## Manifest

\`manifest.json\` records:

- audit-bundle format version
- UTC generation time
- source filename
- SHA-256 fingerprint
- selected validation profile
- record count
- validation summary
- MCPD field coverage when applicable
- an explicit statement that raw data is not embedded

This makes it possible to verify later that the audit corresponds to a specific byte-for-byte source file.

## Fingerprint only

\`\`\`bash
genebank-quality fingerprint FILE.csv
\`\`\`

SHA-256 is used for provenance and integrity comparison. It is not a substitute for access control or encryption.
