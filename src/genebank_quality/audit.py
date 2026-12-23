"""Reproducible audit-bundle generation."""

from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from .coverage import dataset_coverage
from .reporting import issues_to_csv, issues_to_json, render_html_report, summarize_issues
from .validators import ValidationIssue


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def create_audit_bundle(
    source: Path,
    records: list[dict[str, object]],
    issues: list[ValidationIssue],
    profile: str,
    output: Path,
) -> dict[str, object]:
    summary = summarize_issues(issues)
    manifest: dict[str, object] = {
        "audit_bundle_version": "1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_file": source.name,
        "source_sha256": sha256_file(source),
        "profile": profile,
        "record_count": len(records),
        "validation": summary,
        "raw_source_included": False,
    }
    if profile == "mcpd":
        manifest["coverage"] = dataset_coverage(records)

    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "manifest.json",
            json.dumps(manifest, indent=2, ensure_ascii=False),
        )
        archive.writestr("issues.json", issues_to_json(issues))
        archive.writestr("issues.csv", issues_to_csv(issues))
        archive.writestr("report.html", render_html_report(issues, len(records)))
        if profile == "mcpd":
            archive.writestr(
                "coverage.json",
                json.dumps(dataset_coverage(records), indent=2),
            )
        archive.writestr(
            "README.txt",
            "This audit bundle does not include the raw source dataset.\n"
            "Verify source_sha256 in manifest.json against the reviewed file.\n",
        )
    return manifest
