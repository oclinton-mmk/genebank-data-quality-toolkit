"""Defensive CSV reading with delimiter detection and header checks."""

from __future__ import annotations

import csv
from collections.abc import Iterator
from pathlib import Path


class CSVInputError(ValueError):
    """Raised when a CSV cannot be interpreted safely."""


_ALLOWED_DELIMITERS = (",", ";", "\t", "|")


def normalize_delimiter(value: str | None) -> str | None:
    if value is None or value == "auto":
        return None
    if value == r"\t":
        return "\t"
    if value not in _ALLOWED_DELIMITERS:
        raise CSVInputError("Delimiter must be one of ',', ';', '|', '\\t', or 'auto'")
    return value


def detect_delimiter(path: Path, delimiter: str | None = None) -> str:
    explicit = normalize_delimiter(delimiter)
    if explicit is not None:
        return explicit
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        sample = handle.read(65536)
    if not sample:
        raise CSVInputError(f"CSV file is empty: {path}")
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters="".join(_ALLOWED_DELIMITERS))
        return dialect.delimiter
    except csv.Error:
        # Ragged data can confuse Sniffer; retry on the header alone.
        try:
            return csv.Sniffer().sniff(sample.splitlines()[0], delimiters="".join(_ALLOWED_DELIMITERS)).delimiter
        except (csv.Error, IndexError):
            return ","


def _header(reader: csv.DictReader) -> list[str]:
    fieldnames = reader.fieldnames
    if not fieldnames:
        raise CSVInputError("CSV header is missing")
    cleaned = [field.strip() for field in fieldnames]
    if any(not field for field in cleaned):
        raise CSVInputError("CSV contains an empty column name")
    if len(cleaned) != len(set(cleaned)):
        raise CSVInputError("CSV contains duplicate column names")
    if cleaned != fieldnames:
        raise CSVInputError("CSV column names contain leading or trailing whitespace")
    return fieldnames


def read_csv_header(path: Path, delimiter: str | None = None) -> list[str]:
    delim = detect_delimiter(path, delimiter)
    with path.open(newline="", encoding="utf-8-sig") as handle:
        try:
            return _header(csv.DictReader(handle, delimiter=delim, strict=True))
        except csv.Error as exc:
            raise CSVInputError(f"Malformed CSV header: {exc}") from exc


def iter_csv_rows(
    path: Path, delimiter: str | None = None, *, coerce_booleans: bool = True,
) -> Iterator[dict[str, object]]:
    delim = detect_delimiter(path, delimiter)
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle, delimiter=delim, strict=True)
        try:
            _header(reader)
            for row in reader:
                if None in row:
                    raise CSVInputError(
                        f"CSV row {reader.line_num} contains more values than the header"
                    )
                if any(value is None for value in row.values()):
                    raise CSVInputError(
                        f"CSV row {reader.line_num} contains fewer values than the header"
                    )
                normalized: dict[str, object] = dict(row)
                if coerce_booleans and "available" in normalized:
                    value = str(normalized["available"] or "").strip().lower()
                    if value in {"true", "1", "yes"}:
                        normalized["available"] = True
                    elif value in {"false", "0", "no"}:
                        normalized["available"] = False
                yield normalized
        except csv.Error as exc:
            raise CSVInputError(f"Malformed CSV at line {reader.line_num}: {exc}") from exc

def read_csv_rows(
    path: Path,
    delimiter: str | None = None,
    *,
    coerce_booleans: bool = True,
) -> list[dict[str, object]]:
    return list(iter_csv_rows(path, delimiter, coerce_booleans=coerce_booleans))
