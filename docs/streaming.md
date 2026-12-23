# Streaming validation for large collections

`stream-validate` validates CSV data without loading the full collection or full issue list into Python memory.

```bash
genebank-quality stream-validate large_mcpd.csv \
  --profile mcpd \
  --output issues.jsonl
```

Each output line is an independent JSON object. Issue records are followed by one final summary record.

## Duplicate detection

Dataset-level duplicate checks require remembering identifiers across the file. The streaming validator stores only normalized duplicate keys and row numbers in a temporary SQLite index.

Generic profile keys:

- accession number
- DOI

MCPD profile keys:

- `INSTCODE + ACCENUMB`
- normalized PUID/DOI

Raw source rows are not copied into the SQLite index.

## Sensitive identifiers

The temporary SQLite file is deleted when validation finishes, including when validation raises an exception. Ordinary deletion is not guaranteed secure erasure on every filesystem.

If confidentiality matters, direct the temporary index to an encrypted local volume:

```bash
genebank-quality stream-validate large.csv \
  --profile mcpd \
  --temp-dir /path/on/encrypted-volume \
  --output issues.jsonl
```

## Semantic parity

Regression tests compare streaming results with the in-memory validator for generic and MCPD duplicate cases. A streaming optimization should not change validation semantics.

## Why JSONL?

JSON Lines lets downstream tools process findings incrementally instead of waiting for a large JSON array to be materialized.

## Benchmarking

See `benchmarks/README.md`. The included benchmark is synthetic and intended for reproducibility, not marketing claims.
