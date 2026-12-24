"""Version-to-version dataset comparison by stable key."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ChangedRecord:
    key: dict[str, str]
    changed_fields: list[str]
    old_values: dict[str, object] | None = None
    new_values: dict[str, object] | None = None


@dataclass(frozen=True)
class DatasetDiffReport:
    key_fields: list[str]
    old_records: int
    new_records: int
    added: int
    removed: int
    changed: int
    unchanged: int
    added_keys: list[dict[str, str]]
    removed_keys: list[dict[str, str]]
    changes: list[ChangedRecord]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _key(record: Mapping[str, object], key_fields: list[str]) -> tuple[str, ...]:
    values = tuple(
        "" if record.get(field) is None else str(record.get(field)).strip()
        for field in key_fields
    )
    if any(value == "" for value in values):
        missing = [field for field, value in zip(key_fields, values) if value == ""]
        raise ValueError(f"Blank key component(s): {', '.join(missing)}")
    return values


def _index(
    records: Iterable[Mapping[str, object]], key_fields: list[str], label: str
) -> dict[tuple[str, ...], Mapping[str, object]]:
    index: dict[tuple[str, ...], Mapping[str, object]] = {}
    for row_number, record in enumerate(records):
        key = _key(record, key_fields)
        if key in index:
            rendered = " | ".join(key)
            raise ValueError(
                f"Duplicate composite key in {label} dataset at data row {row_number}: {rendered}"
            )
        index[key] = record
    return index


def _key_dict(key: tuple[str, ...], fields: list[str]) -> dict[str, str]:
    return dict(zip(fields, key))


def diff_records(
    old_records: list[Mapping[str, object]],
    new_records: list[Mapping[str, object]],
    *,
    key_fields: list[str],
    ignore_fields: set[str] | None = None,
    include_values: bool = False,
) -> DatasetDiffReport:
    if not key_fields:
        raise ValueError("At least one key field is required")
    if len(set(key_fields)) != len(key_fields) or any(not field.strip() for field in key_fields):
        raise ValueError("Key fields must be unique and non-empty")
    ignore = set(ignore_fields or set()) | set(key_fields)
    old_index = _index(old_records, key_fields, "old")
    new_index = _index(new_records, key_fields, "new")

    old_keys = set(old_index)
    new_keys = set(new_index)
    added_keys = sorted(new_keys - old_keys)
    removed_keys = sorted(old_keys - new_keys)
    shared = sorted(old_keys & new_keys)

    changes: list[ChangedRecord] = []
    unchanged = 0
    for key in shared:
        old = old_index[key]
        new = new_index[key]
        fields = sorted((set(old) | set(new)) - ignore)
        changed_fields = [
            field
            for field in fields
            if (field in old) != (field in new)
            or (old.get(field) if old.get(field) is not None else "")
            != (new.get(field) if new.get(field) is not None else "")
        ]
        if not changed_fields:
            unchanged += 1
            continue
        old_values = (
            {field: old[field] for field in changed_fields if field in old}
            if include_values else None
        )
        new_values = (
            {field: new[field] for field in changed_fields if field in new}
            if include_values else None
        )
        changes.append(
            ChangedRecord(
                key=_key_dict(key, key_fields),
                changed_fields=changed_fields,
                old_values=old_values,
                new_values=new_values,
            )
        )

    return DatasetDiffReport(
        key_fields=key_fields,
        old_records=len(old_records),
        new_records=len(new_records),
        added=len(added_keys),
        removed=len(removed_keys),
        changed=len(changes),
        unchanged=unchanged,
        added_keys=[_key_dict(key, key_fields) for key in added_keys],
        removed_keys=[_key_dict(key, key_fields) for key in removed_keys],
        changes=changes,
    )
