# Rule catalogue and provenance

Validation findings use stable codes such as `mcpd_required`, `latitude_range`, and `duplicate_puid`.

Export the catalogue:

```bash
genebank-quality rules
genebank-quality rules --scope mcpd -o mcpd-rules.json
```

Each entry records:

- code
- title and description
- scope
- default severity
- authority
- referenced standard
- source URL where applicable
- validation kind
- whether authoritative live registry verification would still be required

This distinction matters. A local syntax test for `INSTCODE` can detect malformed structure, but only the authoritative WIEWS registry can establish that an institute code is actually registered.

The catalogue therefore avoids presenting local heuristics as registry truth.
