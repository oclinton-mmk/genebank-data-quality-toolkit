# Configurable validation profiles

Institution-specific rules should not be hard-coded into the generic or MCPD validators.

A JSON profile can add local requirements without forking the package:

```bash
genebank-quality validate examples/custom_profile_data.csv \
  --config examples/profile_strict_inventory.json
```

The same profile can be used with bounded-memory streaming validation:

```bash
genebank-quality stream-validate examples/custom_profile_data.csv \
  --config examples/profile_strict_inventory.json \
  --output issues.jsonl
```

## Supported rules

- required fields with configurable severity
- regular-expression formatting rules
- numeric minimum/maximum ranges
- allow-lists for controlled values
- groups of fields that should be populated together
- free-form provenance metadata

The JSON Schema is available at `schemas/validation-profile.schema.json`.

## Provenance

Profiles should identify where their rules come from. Useful provenance includes an institutional SOP version, a formal standard, a documented database constraint, or a research protocol.

The bundled example profile is deliberately synthetic. It is an example of the mechanism, not an AfricaRice, Genesys, or FAO policy.

## Trust boundary

Profiles can contain regular expressions and should be treated as trusted local configuration. Review profiles obtained from unknown sources before using them.
