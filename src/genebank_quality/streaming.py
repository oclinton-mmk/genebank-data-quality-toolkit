"""Disk-backed validation for large CSV collections."""

from __future__ import annotations

import json
import os
import sqlite3
import tempfile
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

from .csvio import iter_csv_rows
from .identifiers import normalize_accession_number, normalize_doi
from .mcpd import validate_mcpd_record
from .profiles import ValidationProfile, validate_profile_record
from .validators import ValidationIssue, validate_record


@dataclass(frozen=True)
class StreamValidationSummary:
    records: int
    issues: int
    errors: int
    warnings: int
    info: int
    profile: str
    duplicate_issues: int
    used_disk_index: bool = True

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _text(record: dict[str, object], field: str) -> str:
    value = record.get(field)
    return "" if value is None else str(value).strip()


def _keys_for_record(
    record: dict[str, object], profile: str
) -> list[tuple[str, str]]:
    if profile == "generic":
        accession = normalize_accession_number(record.get("accession_number"))
        doi = normalize_doi(record.get("doi"))
        result = []
        if accession:
            result.append(("accession_number", accession))
        if doi:
            result.append(("doi", doi))
        return result
    if profile == "mcpd":
        instcode = _text(record, "INSTCODE")
        accenumb = _text(record, "ACCENUMB")
        puid = normalize_doi(_text(record, "PUID") or _text(record, "DOI"))
        result = []
        if instcode and accenumb:
            result.append(("institute_accession", json.dumps([instcode, accenumb], separators=(",", ":"))))
        if puid:
            result.append(("puid", puid))
        return result
    return []


def _duplicate_issue(row: int, kind: str, key: str) -> ValidationIssue:
    if kind == "accession_number":
        return ValidationIssue(
            row, "accession_number", "duplicate_accession_number", "error",
            f"Duplicate accession number: {key}",
        )
    if kind == "doi":
        return ValidationIssue(row, "doi", "duplicate_doi", "error", f"Duplicate doi: {key}")
    if kind == "puid":
        return ValidationIssue(row, "PUID", "duplicate_puid", "error", f"Duplicate normalized PUID/DOI: {key}")
    if kind == "institute_accession":
        instcode, accenumb = json.loads(key)
        return ValidationIssue(
            row, "INSTCODE+ACCENUMB", "duplicate_institute_accession", "error",
            f"Duplicate accession key within institute: {instcode}:{accenumb}",
        )
    raise ValueError(f"Unknown duplicate key kind: {kind}")


def validate_csv_stream(
    path: Path,
    *,
    profile: str = "generic",
    custom_profile: ValidationProfile | None = None,
    delimiter: str | None = None,
    emit: Callable[[ValidationIssue], None] | None = None,
    temp_dir: Path | None = None,
) -> StreamValidationSummary:
    """Validate a CSV without retaining the collection or issues in memory.

    Duplicate keys are indexed in a temporary SQLite database, so memory use
    remains bounded as input size grows. The raw source data is not copied into
    the SQLite index; only normalized duplicate keys and row numbers are stored.
    """
    if profile not in {"generic", "mcpd", "custom"}:
        raise ValueError("profile must be generic, mcpd, or custom")
    if profile == "custom" and custom_profile is None:
        raise ValueError("custom_profile is required when profile='custom'")

    callback = emit or (lambda issue: None)
    if temp_dir is not None:
        temp_dir.mkdir(parents=True, exist_ok=True)
    fd, db_path = tempfile.mkstemp(
        prefix="genebank-quality-",
        suffix=".sqlite3",
        dir=str(temp_dir) if temp_dir else None,
    )
    os.close(fd)
    conn = sqlite3.connect(db_path)
    records = issues = errors = warnings = info = duplicate_issues = 0

    def record_issue(issue: ValidationIssue, *, duplicate: bool = False) -> None:
        nonlocal issues, errors, warnings, info, duplicate_issues
        issues += 1
        if issue.severity == "error":
            errors += 1
        elif issue.severity == "warning":
            warnings += 1
        else:
            info += 1
        if duplicate:
            duplicate_issues += 1
        callback(issue)

    try:
        conn.execute(
            "CREATE TABLE seen (kind TEXT NOT NULL, key TEXT NOT NULL, row_number INTEGER NOT NULL)"
        )
        conn.execute("CREATE INDEX idx_seen_kind_key ON seen(kind, key)")

        batch: list[tuple[str, str, int]] = []
        for row_number, record in enumerate(iter_csv_rows(path, delimiter)):
            records += 1
            if profile == "generic":
                row_issues = validate_record(record, row=row_number)
            elif profile == "mcpd":
                row_issues = validate_mcpd_record(record, row=row_number)
            else:
                assert custom_profile is not None
                row_issues = validate_profile_record(record, custom_profile, row=row_number)

            for issue in row_issues:
                record_issue(issue)

            for kind, key in _keys_for_record(record, profile):
                batch.append((kind, key, row_number))
            if len(batch) >= 5000:
                conn.executemany("INSERT INTO seen(kind,key,row_number) VALUES (?,?,?)", batch)
                batch.clear()

        if batch:
            conn.executemany("INSERT INTO seen(kind,key,row_number) VALUES (?,?,?)", batch)
        conn.commit()

        if profile in {"generic", "mcpd"}:
            conn.execute(
                """CREATE TEMP TABLE duplicate_keys AS
                   SELECT kind, key
                   FROM seen
                   GROUP BY kind, key
                   HAVING COUNT(*) > 1"""
            )
            cursor = conn.execute(
                """SELECT s.row_number, s.kind, s.key
                   FROM seen AS s
                   INNER JOIN duplicate_keys AS d
                     ON s.kind = d.kind AND s.key = d.key
                   ORDER BY s.row_number, s.kind"""
            )
            for row_number, kind, key in cursor:
                record_issue(_duplicate_issue(int(row_number), str(kind), str(key)), duplicate=True)

        return StreamValidationSummary(
            records=records,
            issues=issues,
            errors=errors,
            warnings=warnings,
            info=info,
            profile=profile,
            duplicate_issues=duplicate_issues,
        )
    finally:
        conn.close()
        try:
            os.unlink(db_path)
        except FileNotFoundError:
            pass
