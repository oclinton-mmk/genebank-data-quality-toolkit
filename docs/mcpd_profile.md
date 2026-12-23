# MCPD-oriented profile

The project implements a deliberately limited MCPD v2.1-oriented validation profile.

## Minimum publication fields

Current Genesys provider guidance identifies these fields as mandatory for publication:

- \`INSTCODE\`
- \`ACCENUMB\`
- \`GENUS\`

The toolkit flags missing values for those fields as errors.

## Additional local checks

The profile also checks:

- WIEWS-like institute-code shape
- genus capitalization
- species lowercase convention
- three-letter origin-country shape
- MCPD-style \`YYYYMMDD\` dates with partial dates represented by zeroes
- latitude and longitude ranges
- incomplete coordinate pairs
- PUID/DOI-like formatting
- duplicate \`INSTCODE + ACCENUMB\` pairs
- duplicate normalized PUID/DOI values

## Important boundaries

These checks are local and deterministic. They do not query:

- live FAO WIEWS institute-code registries
- live DOI registries
- taxonomic authority services
- ISO country-code registries
- Genesys production validation APIs

A value passing a local formatting rule is therefore not proof that the identifier exists or is scientifically correct.

## PDCI is different

Passport Data Completeness Index (PDCI) is a 0–10 completeness measure with conditional weighting. It measures whether relevant passport information is present; it does not certify that populated values are correct.

For that reason this project calls its simple percentage metric **field coverage**, never PDCI.

## References

- MCPD v2.1: https://www.fao.org/plant-treaty/news/news-detail/Updated-version-of-the-Multi-Crop-Passport-Descriptors/
- Genesys MCPD 2.1: https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/mcpd-2.1/
- Minimum requirements: https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/minimum-requirements/
- PDCI: https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/pdci/


## Controlled vocabularies

The MCPD profile validates current documented codes for:

- `SAMPSTAT`
- `COLLSRC`
- `STORAGE` including semicolon-separated multiple storage types
- `MLSSTAT`
- Genesys `AVAILABLE`

When `SAMPSTAT=999`, `COLLSRC=99`, `STORAGE=99`, or `MLSSTAT=99`, the validator also expects a corresponding explanation in `REMARKS` using the documented field prefix.

The profile also flags exact placeholder strings such as `N/A` or `unknown`, because current Genesys preparation guidance recommends blank cells for unavailable information.

## Date validity

MCPD dates use `YYYYMMDD` with zero placeholders for unknown month/day. The validator now checks both the representation and real calendar validity, so impossible complete dates such as `20260231` are rejected while partial dates such as `20260200` remain valid.
