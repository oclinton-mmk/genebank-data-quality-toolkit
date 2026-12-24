# Security and data disclosure

This project may process research or genebank information-system data. Contributions must not expose restricted information.

## Never include

- passwords, API keys, tokens, database URLs, or private keys
- private operational database exports
- personally identifiable information
- embargoed accession information
- sensitive collecting-site coordinates
- confidential partner or request records

Use synthetic reproductions whenever possible.

## Streaming temporary indexes

Large-file duplicate detection uses a temporary SQLite database containing normalized identifier keys and row numbers. Raw source rows are not copied into this index.

The temporary file is deleted after validation, including error paths, but normal deletion is not guaranteed secure erasure on every filesystem. For sensitive identifiers, use `--temp-dir` to place the temporary index on an encrypted local volume.

## Custom profile trust

Custom JSON profiles may contain regular expressions. Treat profile files as trusted local configuration and review profiles from unknown sources before using them.

## Dependency-light design

The runtime package uses the Python standard library. This reduces supply-chain exposure and supports offline use.

## Reporting a security issue

Open a public issue only when the report contains no secrets or exploitable confidential information. For sensitive reports, contact the repository owner privately through GitHub.

Generated findings, duplicate keys, audit bundles and snapshot diffs may expose
identifiers or sensitive values even when the raw input is excluded. Review
reports before sharing. Use trusted profile configurations: custom regular
expressions are not sandboxed. Do not edit source files concurrently with an
audit; the pre/post digest check detects changes but is not a filesystem lock.
