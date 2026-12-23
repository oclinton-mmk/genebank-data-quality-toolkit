# Security and data disclosure

This project operates on data that may originate from research or genebank information systems. Contributions must not expose restricted data.

## Do not report vulnerabilities with sensitive data attached

Never include:

- passwords, API keys, tokens, database URLs, or private keys
- private operational database exports
- personally identifiable information
- embargoed accession information
- sensitive collecting-site coordinates
- confidential partner or request records

Use synthetic reproductions whenever possible.

## Dependency-light design

The core package uses the Python standard library. This reduces supply-chain exposure and makes offline use possible.

## Reporting a security issue

Open a public issue only when the report contains no secrets or exploitable confidential information. For a sensitive security report, contact the repository owner privately through GitHub rather than posting the details publicly.
