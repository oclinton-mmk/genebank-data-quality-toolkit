"""Cardinality-safe join diagnostics."""

from __future__ import annotations
from collections import Counter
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
    if join_type == "inner":
        predicted = matched_rows
    else:
        unmatched_left = sum(lc[key] for key in set(lc) - set(rc))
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

    row_delta = predicted - len(left)
    if many_to_many:
        risk = "high"
    elif cardinality in {"one-to-many", "mixed"} and row_delta > 0:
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
    )
