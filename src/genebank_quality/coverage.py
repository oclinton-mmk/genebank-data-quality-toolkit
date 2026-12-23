"""Transparent completeness metrics.

The score in this module is intentionally NOT the Genesys PDCI. PDCI has its
own conditional weighting algorithm. This module provides a simple 0-100 field
coverage percentage so users can distinguish completeness from correctness.
"""

from __future__ import annotations
from collections.abc import Iterable, Mapping
from .mcpd import MCPD_MANDATORY_FIELDS, MCPD_RECOMMENDED_FIELDS

DEFAULT_COVERAGE_FIELDS = MCPD_MANDATORY_FIELDS + MCPD_RECOMMENDED_FIELDS


def _present(value: object) -> bool:
    return value is not None and str(value).strip() != ""


def record_coverage(
    record: Mapping[str, object],
    fields: tuple[str, ...] = DEFAULT_COVERAGE_FIELDS,
) -> float:
    if not fields:
        return 100.0
    present = sum(_present(record.get(field)) for field in fields)
    return round(100.0 * present / len(fields), 2)


def dataset_coverage(
    records: Iterable[Mapping[str, object]],
    fields: tuple[str, ...] = DEFAULT_COVERAGE_FIELDS,
) -> dict[str, object]:
    rows = list(records)
    total = len(rows)
    per_field = {}
    for field in fields:
        populated = sum(_present(row.get(field)) for row in rows)
        per_field[field] = {
            "populated": populated,
            "total": total,
            "percent": round(100.0 * populated / total, 2) if total else 0.0,
        }
    scores = [record_coverage(row, fields) for row in rows]
    return {
        "records": total,
        "fields": list(fields),
        "mean_record_coverage": round(sum(scores) / total, 2) if total else 0.0,
        "field_coverage": per_field,
        "note": "This is a simple field-coverage metric, not the Genesys PDCI.",
    }
