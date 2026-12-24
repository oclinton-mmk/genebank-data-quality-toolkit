"""Core record-level validation rules."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from collections.abc import Iterable, Mapping

from .identifiers import normalize_accession_number, normalize_doi
from .duplicates import duplicate_keys


@dataclass(frozen=True)
class ValidationIssue:
    row: int
    field: str
    code: str
    severity: str
    message: str


def validate_record(record: Mapping[str, object], row: int = 0) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []

    accession = normalize_accession_number(record.get("accession_number"))
    if not accession:
        issues.append(ValidationIssue(row, "accession_number", "required", "error", "Accession number is required."))

    species = "" if record.get("species") is None else str(record.get("species")).strip()
    if not species:
        issues.append(ValidationIssue(row, "species", "required", "warning", "Species is missing."))

    doi = normalize_doi(record.get("doi"))
    if doi and not doi.startswith("10."):
        issues.append(ValidationIssue(row, "doi", "doi_format", "warning", "DOI does not start with '10.'."))

    quantity = record.get("quantity_g")
    if quantity not in (None, ""):
        try:
            q = float(quantity)
            if not isfinite(q):
                raise ValueError("Non-finite quantity")
            if q < 0:
                issues.append(ValidationIssue(row, "quantity_g", "negative_quantity", "error", "Seed quantity cannot be negative."))
        except (TypeError, ValueError, OverflowError):
            issues.append(ValidationIssue(row, "quantity_g", "not_numeric", "error", "Seed quantity must be numeric."))

    viability = record.get("viability_percent")
    if viability not in (None, ""):
        try:
            v = float(viability)
            if not isfinite(v):
                raise ValueError("Non-finite viability")
            if not 0 <= v <= 100:
                issues.append(ValidationIssue(row, "viability_percent", "out_of_range", "error", "Viability must be between 0 and 100."))
        except (TypeError, ValueError, OverflowError):
            issues.append(ValidationIssue(row, "viability_percent", "not_numeric", "error", "Viability must be numeric."))

    available = record.get("available")
    if available is True and quantity not in (None, ""):
        try:
            if float(quantity) <= 0:
                issues.append(ValidationIssue(row, "available", "availability_quantity_conflict", "warning", "Record is available but quantity is not positive."))
        except (TypeError, ValueError, OverflowError):
            pass

    return issues


def validate_records(records: Iterable[Mapping[str, object]]) -> list[ValidationIssue]:
    materialized = list(records)
    issues: list[ValidationIssue] = []

    for row, record in enumerate(materialized):
        issues.extend(validate_record(record, row=row))

    for field in ("accession_number", "doi"):
        for value, rows in duplicate_keys(materialized, field).items():
            for row in rows:
                issues.append(
                    ValidationIssue(
                        row,
                        field,
                        f"duplicate_{field}",
                        "error",
                        f"Duplicate {field.replace('_', ' ')}: {value}",
                    )
                )
    return issues
