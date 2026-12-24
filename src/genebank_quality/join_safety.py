"""Cardinality-safe join diagnostics."""

from __future__ import annotations
from collections import Counter
from collections.abc import Mapping
import json
from dataclasses import asdict, dataclass
from typing import Literal

JoinType = Literal["inner", "left"]


@dataclass(frozen=True)
class JoinRiskReport:
    join_type: str
    left_rows: int
    right_rows: int
    distinct_left_keys: int
    distinct_right_keys: int
    matched_keys: int
    duplicate_left_keys: dict[str, int]
    duplicate_right_keys: dict[str, int]
    many_to_many_keys: dict[str, dict[str, int]]
    predicted_output_rows: int
    row_delta_vs_left: int
    cardinality: str
    risk: str
    blank_left_rows: int = 0
    blank_right_rows: int = 0
    unmatched_left_rows: int = 0
    unmatched_right_rows: int = 0
    excess_rows_from_multiplication: int = 0

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _clean(values: list[object]) -> list[str]:
    return [
        str(value).strip()
        for value in values
        if value is not None and str(value).strip()
    ]


def analyze_key_join(
    left_values: list[object],
    right_values: list[object],
    join_type: JoinType = "inner",
) -> JoinRiskReport:
    if join_type not in {"inner", "left"}:
        raise ValueError("join_type must be 'inner' or 'left'")

    left = _clean(left_values)
    right = _clean(right_values)
    lc = Counter(left)
    rc = Counter(right)
    matched = set(lc) & set(rc)

    duplicate_left = {k: v for k, v in sorted(lc.items()) if v > 1}
    duplicate_right = {k: v for k, v in sorted(rc.items()) if v > 1}
    many_to_many = {
        key: {"left": lc[key], "right": rc[key], "product": lc[key] * rc[key]}
        for key in sorted(matched)
        if lc[key] > 1 and rc[key] > 1
    }

    matched_rows = sum(lc[key] * rc[key] for key in matched)
    blank_left = len(left_values) - len(left)
    blank_right = len(right_values) - len(right)
    unmatched_left = blank_left + sum(lc[key] for key in set(lc) - matched)
    unmatched_right = blank_right + sum(rc[key] for key in set(rc) - matched)
    excess = sum(lc[key] * (rc[key] - 1) for key in matched)
    if join_type == "inner":
        predicted = matched_rows
    else:
        predicted = matched_rows + unmatched_left

    matched_left_dupes = any(lc[k] > 1 for k in matched)
    matched_right_dupes = any(rc[k] > 1 for k in matched)

    if many_to_many:
        cardinality = "many-to-many"
    elif matched_left_dupes and matched_right_dupes:
        cardinality = "mixed"
    elif matched_left_dupes:
        cardinality = "many-to-one"
    elif matched_right_dupes:
        cardinality = "one-to-many"
    else:
        cardinality = "one-to-one"

    row_delta = predicted - len(left_values)
    if many_to_many:
        risk = "high"
    elif excess > 0:
        risk = "medium"
    else:
        risk = "low"

    return JoinRiskReport(
        join_type=join_type,
        left_rows=len(left_values),
        right_rows=len(right_values),
        distinct_left_keys=len(lc),
        distinct_right_keys=len(rc),
        matched_keys=len(matched),
        duplicate_left_keys=duplicate_left,
        duplicate_right_keys=duplicate_right,
        many_to_many_keys=many_to_many,
        predicted_output_rows=predicted,
        row_delta_vs_left=row_delta,
        cardinality=cardinality,
        risk=risk,
        blank_left_rows=blank_left,
        blank_right_rows=blank_right,
        unmatched_left_rows=unmatched_left,
        unmatched_right_rows=unmatched_right,
        excess_rows_from_multiplication=excess,
    )


def analyze_record_join(
    left_records: list[Mapping[str, object]],
    right_records: list[Mapping[str, object]],
    *,
    left_fields: list[str],
    right_fields: list[str],
    join_type: JoinType = "inner",
) -> JoinRiskReport:
    """Compare one or more corresponding key columns without delimiter collisions.

    Keys are trimmed and case-sensitive; blank components never match.
    Composite diagnostic keys are encoded as JSON arrays of strings.
    """
    if not left_fields or len(left_fields) != len(right_fields):
        raise ValueError("Left and right key lists must have equal, non-zero length")
    for fields in (left_fields, right_fields):
        if len(set(fields)) != len(fields) or any(not field.strip() for field in fields):
            raise ValueError("Join key field names must be unique and non-empty")

    def keys(records: list[Mapping[str, object]], fields: list[str]) -> list[object]:
        result = []
        for record in records:
            values = ["" if record.get(field) is None else str(record[field]).strip()
                      for field in fields]
            if not all(values):
                result.append(None)
            elif len(fields) == 1:
                result.append(values[0])
            else:
                result.append(json.dumps(values, ensure_ascii=False, separators=(",", ":")))
        return result

    return analyze_key_join(keys(left_records, left_fields), keys(right_records, right_fields), join_type)
