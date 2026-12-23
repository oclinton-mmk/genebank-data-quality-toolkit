# Cardinality-safe joins

A technically valid SQL or pandas join can still be analytically wrong.

If a key appears twice on the left and three times on the right, an inner join produces six rows for that key. When this is unexpected, totals, counts, distributions, and downstream availability metrics can all be distorted.

The join-safety module calculates this multiplication **before** the join.

## Example

Left key counts:

\`\`\`text
A001  1
A002  2
A003  1
\`\`\`

Right key counts:

\`\`\`text
A001  1
A002  3
A004  1
\`\`\`

For \`A002\`, the predicted join contribution is:

\`\`\`text
2 × 3 = 6 rows
\`\`\`

The toolkit reports the join as many-to-many and high risk.

## Why this matters in genebank data

Common risk points include:

- accession-to-inventory joins
- accession-to-viability joins
- DOI reconciliation
- historical identifier crosswalks
- request/distribution histories
- characterization datasets with repeated observations

The goal is not to prohibit one-to-many relationships. The goal is to make the expected cardinality explicit before aggregation or reporting.
