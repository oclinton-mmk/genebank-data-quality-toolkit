"""Machine-readable rule catalogue with provenance."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass

MCPD_REFERENCE = "https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/mcpd-2.1/"
MINIMUM_REFERENCE = "https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/minimum-requirements/"
PDCI_REFERENCE = "https://docs.genesys-pgr.org/docs/providers/preparing-mcpd/pdci/"
WIEWS_REFERENCE = "https://www.fao.org/wiews/en"


@dataclass(frozen=True)
class RuleMetadata:
    code: str
    title: str
    scope: str
    default_severity: str
    authority: str
    standard: str | None
    reference: str | None
    validation_kind: str
    description: str
    live_registry_required: bool = False


_RULES = [
    RuleMetadata("required", "Required generic field", "generic", "error", "project", None, None, "local", "A required generic field is empty."),
    RuleMetadata("doi_format", "DOI presentation check", "generic", "warning", "project", None, None, "local-format", "A supplied DOI-like value does not begin with 10. after normalization."),
    RuleMetadata("negative_quantity", "Negative seed quantity", "generic", "error", "project", None, None, "local", "Seed quantity is below zero."),
    RuleMetadata("not_numeric", "Numeric field contains non-numeric data", "generic", "error", "project", None, None, "local", "A field expected to contain a number cannot be parsed."),
    RuleMetadata("out_of_range", "Percentage outside 0-100", "generic", "error", "project", None, None, "local", "A percentage value is outside the inclusive 0-100 range."),
    RuleMetadata("availability_quantity_conflict", "Availability conflicts with quantity", "generic", "warning", "project", None, None, "business-consistency", "An inventory is marked available while its quantity is non-positive."),
    RuleMetadata("duplicate_accession_number", "Duplicate accession identifier", "generic", "error", "project", None, None, "dataset", "The normalized accession identifier appears more than once."),
    RuleMetadata("duplicate_doi", "Duplicate DOI", "generic", "error", "project", None, None, "dataset", "The normalized DOI appears more than once."),
    RuleMetadata("mcpd_required", "Genesys minimum publication field missing", "mcpd", "error", "Genesys", "MCPD 2.1", MINIMUM_REFERENCE, "local", "INSTCODE, ACCENUMB, or GENUS is missing."),
    RuleMetadata("instcode_format", "WIEWS INSTCODE shape", "mcpd", "warning", "FAO WIEWS", "MCPD 2.1", WIEWS_REFERENCE, "local-format", "INSTCODE does not match the documented three-uppercase-letters plus 3-4 digits shape. Existence is not checked.", True),
    RuleMetadata("genus_case", "Genus capitalization", "mcpd", "warning", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "local-format", "GENUS does not use conventional capitalization."),
    RuleMetadata("species_case", "Species epithet capitalization", "mcpd", "warning", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "local-format", "SPECIES is not lowercase."),
    RuleMetadata("country_code_format", "Origin country code shape", "mcpd", "warning", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "local-format", "ORIGCTY is not a three-letter uppercase code. Registry validity is not checked."),
    RuleMetadata("mcpd_date_format", "MCPD date format", "mcpd", "error", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "local-format", "Date does not follow YYYYMMDD with allowed zero placeholders."),
    RuleMetadata("coordinate_pair_incomplete", "Incomplete coordinate pair", "mcpd", "warning", "project", "MCPD 2.1", MCPD_REFERENCE, "business-consistency", "Only one of decimal latitude and longitude is supplied."),
    RuleMetadata("latitude_range", "Latitude outside valid range", "mcpd", "error", "project", "MCPD 2.1", MCPD_REFERENCE, "local", "Latitude is not numeric or is outside -90 to 90."),
    RuleMetadata("longitude_range", "Longitude outside valid range", "mcpd", "error", "project", "MCPD 2.1", MCPD_REFERENCE, "local", "Longitude is not numeric or is outside -180 to 180."),
    RuleMetadata("puid_doi_format", "PUID DOI-like format", "mcpd", "warning", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "local-format", "PUID does not normalize to a DOI-like value beginning with 10."),
    RuleMetadata("placeholder_value", "Placeholder used for missing MCPD data", "mcpd", "warning", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "local", "A placeholder such as N/A or unknown is used where missing MCPD data should normally be blank."),
    RuleMetadata("sampstat_code", "Invalid SAMPSTAT controlled value", "mcpd", "error", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "controlled-vocabulary", "SAMPSTAT is not in the MCPD biological-status code list."),
    RuleMetadata("collsrc_code", "Invalid COLLSRC controlled value", "mcpd", "error", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "controlled-vocabulary", "COLLSRC is not in the MCPD collecting-source code list."),
    RuleMetadata("storage_code", "Invalid STORAGE controlled value", "mcpd", "error", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "controlled-vocabulary", "STORAGE contains a code outside the MCPD storage list."),
    RuleMetadata("storage_separator_format", "STORAGE separator formatting", "mcpd", "warning", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "local-format", "Multiple STORAGE values should be semicolon-separated without spaces."),
    RuleMetadata("mlsstat_code", "Invalid MLSSTAT controlled value", "mcpd", "error", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "controlled-vocabulary", "MLSSTAT is not one of 0, 1, or 99."),
    RuleMetadata("available_code", "Invalid Genesys AVAILABLE value", "mcpd", "error", "Genesys", "Genesys MCPD extension", MCPD_REFERENCE, "controlled-vocabulary", "AVAILABLE is not 0, 1, or blank."),
    RuleMetadata("remarks_required_for_other", "Missing REMARKS explanation for Other code", "mcpd", "warning", "Genesys", "MCPD 2.1", MCPD_REFERENCE, "cross-field", "A 99/999 Other code should be explained in REMARKS using the relevant field prefix."),
    RuleMetadata("duplicate_institute_accession", "Duplicate institute/accession key", "mcpd", "error", "project", "MCPD 2.1", MCPD_REFERENCE, "dataset", "The INSTCODE + ACCENUMB composite key appears more than once."),
    RuleMetadata("duplicate_puid", "Duplicate PUID", "mcpd", "error", "project", "MCPD 2.1", MCPD_REFERENCE, "dataset", "The normalized PUID/DOI appears more than once."),
    RuleMetadata("profile_required", "Configured required field missing", "custom-profile", "error", "profile-author", None, None, "local", "A field marked required by the selected profile is empty."),
    RuleMetadata("profile_pattern", "Configured pattern mismatch", "custom-profile", "warning", "profile-author", None, None, "local-format", "A field does not match a configured regular expression."),
    RuleMetadata("profile_range", "Configured numeric range violation", "custom-profile", "error", "profile-author", None, None, "local", "A numeric field is outside the configured bounds."),
    RuleMetadata("profile_allowed_value", "Configured controlled value violation", "custom-profile", "warning", "profile-author", None, None, "local", "A field contains a value outside a configured allow-list."),
    RuleMetadata("profile_pair", "Configured paired fields incomplete", "custom-profile", "warning", "profile-author", None, None, "business-consistency", "Only part of a configured field pair is populated."),
]

RULES = {rule.code: rule for rule in _RULES}


def get_rule(code: str) -> RuleMetadata | None:
    return RULES.get(code)


def rule_catalogue(scope: str | None = None) -> list[dict[str, object]]:
    rules = _RULES if scope is None else [r for r in _RULES if r.scope == scope]
    return [asdict(rule) for rule in sorted(rules, key=lambda r: (r.scope, r.code))]


def rules_json(scope: str | None = None) -> str:
    return json.dumps(rule_catalogue(scope), indent=2, ensure_ascii=False)
