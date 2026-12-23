"""Duplicate detection helpers."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping

from .identifiers import normalize_accession_number, normalize_doi


def duplicate_keys(records: Iterable[Mapping[str, object]], field: str) -> dict[str, list[int]]:
    """Return normalized duplicate values mapped to zero-based row indexes."""
    groups: dict[str, list[int]] = defaultdict(list)
    for index, record in enumerate(records):
        raw = record.get(field)
        if field == "accession_number":
            key = normalize_accession_number(raw)
        elif field == "doi":
            key = normalize_doi(raw)
        else:
            key = "" if raw is None else str(raw).strip()
        if key:
            groups[key].append(index)
    return {key: rows for key, rows in groups.items() if len(rows) > 1}
