# Dataset snapshot diff

Genebank data changes over time: taxonomy is corrected, identifiers are reconciled, availability changes, and passport metadata improves.

The `diff` command compares two snapshots by a stable key:

```bash
genebank-quality diff \
  --old snapshot_2025.csv \
  --new snapshot_2026.csv \
  --key INSTCODE \
  --key ACCENUMB \
  --ignore LASTMODIFIED \
  --output changes.json
```

The report counts added, removed, changed, and unchanged records and lists which fields changed for each shared key.

Changed values are **not included by default**. This reduces accidental disclosure when diff reports are shared.

To include values explicitly:

```bash
genebank-quality diff \
  --old old.csv --new new.csv \
  --key INSTCODE --key ACCENUMB \
  --include-values
```

Duplicate or blank key components cause the comparison to fail rather than silently choosing one record.
