"""MCPD v2.1-oriented validation helpers.

Checks are local and deterministic. Authoritative institute registration,
taxonomy, DOI resolution, and country-code existence require external sources.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Mapping
from datetime import date

from .identifiers import normalize_doi
from .validators import ValidationIssue

MCPD_MANDATORY_FIELDS = ("INSTCODE", "ACCENUMB", "GENUS")
MCPD_RECOMMENDED_FIELDS = (
    "SPECIES", "COLLNUMB", "ACCENAME", "ORIGCTY",
    "SAMPSTAT", "MLSSTAT", "STORAGE",
)

SAMPSTAT_CODES = {
    "100","110","120","130","200","300","400","410","411","412","413","414",
    "415","416","420","421","422","423","500","600","999",
}
COLLSRC_CODES = {"10","11","12","13","14","15","20","21","22","23","24","25","26","27","28","30","40","50","60","61","62","99"}
STORAGE_CODES = {"10","11","12","13","20","30","40","50","99"}
MLSSTAT_CODES = {"0","1","99"}
AVAILABLE_CODES = {"0","1"}

_DATE_FIELDS = ("ACQDATE", "COLLDATE")
_INSTCODE_RE = re.compile(r"^[A-Z]{3}\d{3,4}$")
_COUNTRY_RE = re.compile(r"^[A-Z]{3}$")
_PLACEHOLDERS = {"N/A", "NA", "UNKNOWN", "NULL", "NONE"}


def _text(record: Mapping[str, object], field: str) -> str:
    value = record.get(field)
    return "" if value is None else str(value).strip()


def _valid_partial_date(value: str) -> bool:
    """Accept MCPD YYYYMMDD, allowing 00 for unknown month/day."""
    if not re.fullmatch(r"\d{8}", value):
        return False
    year, month, day = int(value[:4]), int(value[4:6]), int(value[6:8])
    if year == 0:
        return False
    if month == 0:
        return day == 0
    if not 1 <= month <= 12:
        return False
    if day == 0:
        return True
    try:
        date(year, month, day)
    except ValueError:
        return False
    return True


def _validate_single_code(
    issues: list[ValidationIssue],
    record: Mapping[str, object],
    row: int,
    field: str,
    allowed: set[str],
    code: str,
) -> None:
    value = _text(record, field)
    if value and value not in allowed:
        issues.append(
            ValidationIssue(
                row, field, code, "error",
                f"{field} contains unsupported code {value!r}.",
            )
        )


def _validate_storage(
    issues: list[ValidationIssue], record: Mapping[str, object], row: int
) -> None:
    value = _text(record, "STORAGE")
    if not value:
        return
    if " " in value:
        issues.append(
            ValidationIssue(
                row, "STORAGE", "storage_separator_format", "warning",
                "STORAGE multiple values should be separated by semicolons without spaces.",
            )
        )
    values = value.split(";")
    invalid = [item for item in values if item not in STORAGE_CODES]
    if invalid:
        issues.append(
            ValidationIssue(
                row, "STORAGE", "storage_code", "error",
                f"STORAGE contains unsupported code(s): {', '.join(invalid)}.",
            )
        )


def _remarks_has(record: Mapping[str, object], prefix: str) -> bool:
    remarks = _text(record, "REMARKS")
    return any(part.startswith(prefix + ":") for part in remarks.split(";") if part)


def validate_mcpd_record(
    record: Mapping[str, object], row: int = 0
) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []

    for field in MCPD_MANDATORY_FIELDS:
        if not _text(record, field):
            issues.append(
                ValidationIssue(
                    row, field, "mcpd_required", "error",
                    f"{field} is required by the Genesys minimum publication profile.",
                )
            )

    for field, raw in record.items():
        value = "" if raw is None else str(raw).strip()
        if value.upper() in _PLACEHOLDERS:
            issues.append(
                ValidationIssue(
                    row, str(field), "placeholder_value", "warning",
                    "Missing MCPD values should normally be blank rather than placeholder text.",
                )
            )

    instcode = _text(record, "INSTCODE")
    if instcode and not _INSTCODE_RE.fullmatch(instcode):
        issues.append(
            ValidationIssue(
                row, "INSTCODE", "instcode_format", "warning",
                "INSTCODE should match the documented Genesys/WIEWS shape: three uppercase letters followed by 3-4 digits; live WIEWS registration is not checked.",
            )
        )

    genus = _text(record, "GENUS")
    if genus and not (genus[0].isupper() and genus[1:] == genus[1:].lower()):
        issues.append(ValidationIssue(row, "GENUS", "genus_case", "warning", "GENUS should normally start with an uppercase letter and continue in lowercase."))

    species = _text(record, "SPECIES")
    if species and species != "sp." and species != species.lower():
        issues.append(ValidationIssue(row, "SPECIES", "species_case", "warning", "SPECIES should normally contain the lowercase specific epithet."))

    origin = _text(record, "ORIGCTY")
    if origin and not _COUNTRY_RE.fullmatch(origin):
        issues.append(ValidationIssue(row, "ORIGCTY", "country_code_format", "warning", "ORIGCTY should use a three-letter uppercase ISO 3166-1 code or an applicable historical MCPD code."))

    for field in _DATE_FIELDS:
        value = _text(record, field)
        if value and not _valid_partial_date(value):
            issues.append(ValidationIssue(row, field, "mcpd_date_format", "error", f"{field} should use a valid MCPD YYYYMMDD date; 00 may represent an unknown month/day."))

    lat = _text(record, "DECLATITUDE")
    lon = _text(record, "DECLONGITUDE")
    if bool(lat) != bool(lon):
        issues.append(ValidationIssue(row, "DECLATITUDE/DECLONGITUDE", "coordinate_pair_incomplete", "warning", "Decimal latitude and longitude should normally be supplied as a pair."))

    if lat:
        try:
            if not -90 <= float(lat) <= 90:
                raise ValueError
        except ValueError:
            issues.append(ValidationIssue(row, "DECLATITUDE", "latitude_range", "error", "DECLATITUDE must be numeric and between -90 and 90."))

    if lon:
        try:
            if not -180 <= float(lon) <= 180:
                raise ValueError
        except ValueError:
            issues.append(ValidationIssue(row, "DECLONGITUDE", "longitude_range", "error", "DECLONGITUDE must be numeric and between -180 and 180."))

    puid = _text(record, "PUID") or _text(record, "DOI")
    if puid and not normalize_doi(puid).startswith("10."):
        issues.append(ValidationIssue(row, "PUID", "puid_doi_format", "warning", "For Genesys, PUID is expected to be a DOI-like identifier beginning with 10."))

    _validate_single_code(issues, record, row, "SAMPSTAT", SAMPSTAT_CODES, "sampstat_code")
    _validate_single_code(issues, record, row, "COLLSRC", COLLSRC_CODES, "collsrc_code")
    _validate_single_code(issues, record, row, "MLSSTAT", MLSSTAT_CODES, "mlsstat_code")
    _validate_single_code(issues, record, row, "AVAILABLE", AVAILABLE_CODES, "available_code")
    _validate_storage(issues, record, row)

    for field, other_code in (("SAMPSTAT", "999"), ("COLLSRC", "99"), ("STORAGE", "99"), ("MLSSTAT", "99")):
        values = _text(record, field).split(";")
        if other_code in values and not _remarks_has(record, field):
            issues.append(
                ValidationIssue(
                    row, "REMARKS", "remarks_required_for_other", "warning",
                    f"{field} uses the 'Other' code and should be explained in REMARKS with prefix {field}:.",
                )
            )

    return issues


def validate_mcpd_records(
    records: Iterable[Mapping[str, object]],
) -> list[ValidationIssue]:
    rows = list(records)
    issues: list[ValidationIssue] = []

    for index, record in enumerate(rows):
        issues.extend(validate_mcpd_record(record, row=index))

    keys = [(_text(record, "INSTCODE"), _text(record, "ACCENUMB")) for record in rows]
    counts = Counter(key for key in keys if all(key))
    duplicates = {key for key, count in counts.items() if count > 1}
    for index, key in enumerate(keys):
        if key in duplicates:
            issues.append(
                ValidationIssue(
                    index, "INSTCODE+ACCENUMB", "duplicate_institute_accession",
                    "error", f"Duplicate accession key within institute: {key[0]}:{key[1]}",
                )
            )

    dois = [
        normalize_doi(_text(record, "PUID") or _text(record, "DOI"))
        for record in rows
    ]
    doi_counts = Counter(value for value in dois if value)
    for index, value in enumerate(dois):
        if value and doi_counts[value] > 1:
            issues.append(
                ValidationIssue(
                    index, "PUID", "duplicate_puid", "error",
                    f"Duplicate normalized PUID/DOI: {value}",
                )
            )
    return issues
