"""MCPD v2.1-oriented validation helpers.

This module implements lightweight, transparent checks for common MCPD formatting
and Genesys minimum-publication requirements. It does not query live WIEWS,
taxonomy, DOI, or country registries.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Mapping

from .identifiers import normalize_doi
from .validators import ValidationIssue

MCPD_MANDATORY_FIELDS = ("INSTCODE", "ACCENUMB", "GENUS")
MCPD_RECOMMENDED_FIELDS = (
    "SPECIES", "COLLNUMB", "ACCENAME", "ORIGCTY",
    "SAMPSTAT", "MLSSTAT", "STORAGE",
)

_DATE_FIELDS = ("ACQDATE", "COLLDATE")
_INSTCODE_RE = re.compile(r"^[A-Z]{3}\d+$")
_COUNTRY_RE = re.compile(r"^[A-Z]{3}$")


def _text(record: Mapping[str, object], field: str) -> str:
    value = record.get(field)
    return "" if value is None else str(value).strip()


def _valid_partial_date(value: str) -> bool:
    """Accept MCPD-style YYYYMMDD with 00 for unknown month/day."""
    if not re.fullmatch(r"\d{8}", value):
        return False
    year = int(value[:4])
    month = int(value[4:6])
    day = int(value[6:8])
    if year == 0 or month > 12 or day > 31:
        return False
    if month == 0 and day != 0:
        return False
    return True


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

    instcode = _text(record, "INSTCODE")
    if instcode and not _INSTCODE_RE.fullmatch(instcode):
        issues.append(
            ValidationIssue(
                row, "INSTCODE", "instcode_format", "warning",
                "INSTCODE should look like an uppercase ISO alpha-3 country code followed by digits; live WIEWS validation is not performed.",
            )
        )

    genus = _text(record, "GENUS")
    if genus and not (genus[0].isupper() and genus[1:] == genus[1:].lower()):
        issues.append(
            ValidationIssue(
                row, "GENUS", "genus_case", "warning",
                "GENUS should normally start with an uppercase letter and continue in lowercase.",
            )
        )

    species = _text(record, "SPECIES")
    if species and species != "sp." and species != species.lower():
        issues.append(
            ValidationIssue(
                row, "SPECIES", "species_case", "warning",
                "SPECIES should normally contain the lowercase specific epithet.",
            )
        )

    origin = _text(record, "ORIGCTY")
    if origin and not _COUNTRY_RE.fullmatch(origin):
        issues.append(
            ValidationIssue(
                row, "ORIGCTY", "country_code_format", "warning",
                "ORIGCTY should use a three-letter uppercase country code.",
            )
        )

    for field in _DATE_FIELDS:
        value = _text(record, field)
        if value and not _valid_partial_date(value):
            issues.append(
                ValidationIssue(
                    row, field, "mcpd_date_format", "error",
                    f"{field} should use MCPD YYYYMMDD format; 00 may represent unknown month/day.",
                )
            )

    lat = _text(record, "DECLATITUDE")
    lon = _text(record, "DECLONGITUDE")
    if bool(lat) != bool(lon):
        issues.append(
            ValidationIssue(
                row, "DECLATITUDE/DECLONGITUDE", "coordinate_pair_incomplete",
                "warning", "Decimal latitude and longitude should normally be supplied as a pair.",
            )
        )

    if lat:
        try:
            if not -90 <= float(lat) <= 90:
                raise ValueError
        except ValueError:
            issues.append(
                ValidationIssue(
                    row, "DECLATITUDE", "latitude_range", "error",
                    "DECLATITUDE must be numeric and between -90 and 90.",
                )
            )

    if lon:
        try:
            if not -180 <= float(lon) <= 180:
                raise ValueError
        except ValueError:
            issues.append(
                ValidationIssue(
                    row, "DECLONGITUDE", "longitude_range", "error",
                    "DECLONGITUDE must be numeric and between -180 and 180.",
                )
            )

    puid = _text(record, "PUID") or _text(record, "DOI")
    if puid and not normalize_doi(puid).startswith("10."):
        issues.append(
            ValidationIssue(
                row, "PUID", "puid_doi_format", "warning",
                "For Genesys, PUID is expected to be a DOI-like identifier beginning with 10.",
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
