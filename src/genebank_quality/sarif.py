"""SARIF 2.1.0 serialization for validation findings."""

from __future__ import annotations

import json
from pathlib import Path

from .rules import get_rule
from .validators import ValidationIssue

SARIF_SCHEMA = "https://json.schemastore.org/sarif-2.1.0.json"


def _level(severity: str) -> str:
    return {"error": "error", "warning": "warning", "info": "note"}.get(severity, "note")


def issues_to_sarif(
    issues: list[ValidationIssue],
    artifact: Path,
    *,
    tool_version: str = "0.3.0",
) -> str:
    codes = sorted({issue.code for issue in issues})
    rules = []
    for code in codes:
        meta = get_rule(code)
        rule: dict[str, object] = {
            "id": code,
            "shortDescription": {"text": meta.title if meta else code},
        }
        if meta:
            rule["fullDescription"] = {"text": meta.description}
            rule["defaultConfiguration"] = {"level": _level(meta.default_severity)}
            properties = {
                "scope": meta.scope,
                "authority": meta.authority,
                "validationKind": meta.validation_kind,
                "liveRegistryRequired": meta.live_registry_required,
            }
            if meta.standard:
                properties["standard"] = meta.standard
            rule["properties"] = properties
            if meta.reference:
                rule["helpUri"] = meta.reference
        rules.append(rule)

    results = []
    for issue in issues:
        results.append({
            "ruleId": issue.code,
            "level": _level(issue.severity),
            "message": {"text": issue.message},
            "locations": [{
                "physicalLocation": {
                    "artifactLocation": {"uri": artifact.name},
                    "region": {"startLine": issue.row + 2, "startColumn": 1},
                },
                "logicalLocations": [{"name": issue.field, "kind": "field"}],
            }],
            "properties": {
                "field": issue.field,
                "dataRow": issue.row,
                "csvLine": issue.row + 2,
            },
        })

    payload = {
        "$schema": SARIF_SCHEMA,
        "version": "2.1.0",
        "runs": [{
            "tool": {
                "driver": {
                    "name": "genebank-data-quality-toolkit",
                    "version": tool_version,
                    "informationUri": "https://github.com/oclinton-mmk/genebank-data-quality-toolkit",
                    "rules": rules,
                }
            },
            "artifacts": [{"location": {"uri": artifact.name}}],
            "results": results,
        }],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)
