# Minimal example data dictionary

The toolkit starts with a small cross-system schema. It is not a replacement for MCPD, institutional schemas, or crop-specific descriptors.

| Field | Type | Purpose |
|---|---|---|
| `accession_number` | string | Local or institutional accession identifier |
| `doi` | string, optional | Persistent DOI associated with the accession |
| `species` | string, optional | Taxonomic species assignment |
| `quantity_g` | number, optional | Seed quantity in grams in the example inventory |
| `viability_percent` | number, optional | Viability percentage on a 0–100 scale |
| `available` | boolean, optional | Whether the example inventory is available |

Real genebank systems often separate accession, inventory, viability, acquisition, characterization and distribution entities. The flattened example is intentionally simple for teaching and testing.
