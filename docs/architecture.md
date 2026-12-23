# Architecture

The project is intentionally dependency-light.

## Layers

### 1. Normalization

\`identifiers.py\` provides conservative transformations used for comparison. It avoids aggressive cleaning that could collapse genuinely distinct identifiers.

### 2. Validation

\`validators.py\` contains generic accession/inventory rules.

\`mcpd.py\` contains standards-oriented checks with explicit boundaries around external authority.

### 3. Completeness

\`coverage.py\` measures field presence separately from correctness.

### 4. Relational integrity

\`join_safety.py\` predicts cardinality and row multiplication before a join is executed.

### 5. Reporting

\`reporting.py\` serializes findings and generates a self-contained HTML audit report.

### 6. Interfaces

\`cli.py\` exposes the same core functions to scripts, terminals, and CI pipelines.

## Design rule

Core validation code should remain usable without network access. Registry-backed checks should be optional adapters rather than hidden dependencies.
