# SARIF output

The validator can emit SARIF 2.1.0:

```bash
genebank-quality validate examples/mcpd_accessions.csv \
  --profile mcpd \
  --format sarif \
  --output findings.sarif
```

SARIF output includes stable rule IDs, severity, CSV line numbers, field names, provenance metadata, and help URLs when the rule catalogue has an authoritative reference.

The project currently targets SARIF 2.1.0, the current OASIS Standard. SARIF 2.2 is still under standards development, so the repository does not emit a draft format by default.

SARIF is useful when a data-quality pipeline wants a standard static-analysis interchange format instead of a project-specific JSON structure.
