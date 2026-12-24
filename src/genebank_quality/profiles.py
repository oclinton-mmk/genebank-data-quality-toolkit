"""Configurable, dependency-free validation profiles."""

from __future__ import annotations

import json
import re
from math import isfinite
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from .validators import ValidationIssue


class ProfileError(ValueError):
    """Raised when a validation profile is malformed."""


@dataclass(frozen=True)
class ValidationProfile:
    name: str
    version: str
    description: str
    provenance: dict[str, object]
    required_fields: dict[str, str]
    patterns: dict[str, dict[str, object]]
    ranges: dict[str, dict[str, object]]
    allowed_values: dict[str, dict[str, object]]
    paired_fields: list[dict[str, object]]


_ALLOWED_SEVERITIES = {"error", "warning", "info"}


def _severity(value: object, default: str) -> str:
    severity = str(value or default).lower()
    if severity not in _ALLOWED_SEVERITIES:
        raise ProfileError(f"Invalid severity: {severity}")
    return severity


def _mapping(value: object, field: str) -> dict[str, object]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ProfileError(f"{field} must be an object")
    return value


def _check_keys(spec: dict, allowed: set[str], label: str) -> None:
    unknown = set(spec) - allowed
    if unknown:
        raise ProfileError(f"Unknown {label} keys: {sorted(unknown)}")


def _fields(values: list, label: str) -> list[str]:
    if any(not isinstance(field, str) or not field.strip() for field in values):
        raise ProfileError(f"{label} must contain non-empty strings")
    if len(set(values)) != len(values):
        raise ProfileError(f"{label} must not contain duplicates")
    return values


def _unique_object(items: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in items:
        if key in result:
            raise ProfileError(f"Duplicate JSON property: {key}")
        result[key] = value
    return result


def load_profile(path: Path) -> ValidationProfile:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    except json.JSONDecodeError as exc:
        raise ProfileError(f"Invalid JSON profile: {exc}") from exc
    if not isinstance(payload, dict):
        raise ProfileError("Profile root must be an object")

    _check_keys(payload, {"name", "version", "description", "provenance", "required_fields",
                            "patterns", "ranges", "allowed_values", "paired_fields"}, "profile")
    if any(not isinstance(payload.get(key), str) for key in ("name", "version")):
        raise ProfileError("Profile name and version must be strings")
    name = payload["name"].strip()
    version = payload["version"].strip()
    if not name or not version:
        raise ProfileError("Profile requires non-empty name and version")

    raw_required = payload.get("required_fields", {})
    required_fields: dict[str, str] = {}
    if isinstance(raw_required, list):
        required_fields = {field: "error" for field in _fields(raw_required, "required_fields")}
    elif isinstance(raw_required, dict):
        required_fields = {
            str(field): _severity(severity, "error")
            for field, severity in raw_required.items()
        }
    else:
        raise ProfileError("required_fields must be a list or object")

    patterns = _mapping(payload.get("patterns"), "patterns")
    normalized_patterns: dict[str, dict[str, object]] = {}
    for field, spec in patterns.items():
        if not isinstance(spec, dict):
            raise ProfileError(f"Pattern spec for {field} must be an object")
        _check_keys(spec, {"pattern", "severity", "message"}, f"pattern {field}")
        pattern = spec.get("pattern", "")
        if not isinstance(pattern, str) or not pattern or len(pattern) > 500:
            raise ProfileError(f"Pattern for {field} must be 1-500 characters")
        try:
            re.compile(pattern)
        except re.error as exc:
            raise ProfileError(f"Invalid regex for {field}: {exc}") from exc
        normalized_patterns[str(field)] = {
            "pattern": pattern,
            "severity": _severity(spec.get("severity"), "warning"),
            "message": str(spec.get("message") or f"{field} does not match the configured pattern."),
        }

    ranges = _mapping(payload.get("ranges"), "ranges")
    normalized_ranges: dict[str, dict[str, object]] = {}
    for field, spec in ranges.items():
        if not isinstance(spec, dict):
            raise ProfileError(f"Range spec for {field} must be an object")
        _check_keys(spec, {"min", "max", "severity", "message"}, f"range {field}")
        minimum = spec.get("min")
        maximum = spec.get("max")
        if minimum is None and maximum is None:
            raise ProfileError(f"Range for {field} needs min and/or max")
        try:
            minimum = None if minimum is None else float(minimum)
            maximum = None if maximum is None else float(maximum)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ProfileError(f"Range bounds for {field} must be numeric") from exc
        if any(bound is not None and not isfinite(bound) for bound in (minimum, maximum)):
            raise ProfileError(f"Range bounds for {field} must be finite")
        if minimum is not None and maximum is not None and minimum > maximum:
            raise ProfileError(f"Range min exceeds max for {field}")
        normalized_ranges[str(field)] = {
            "min": minimum,
            "max": maximum,
            "severity": _severity(spec.get("severity"), "error"),
            "message": str(spec.get("message") or f"{field} is outside the configured range."),
        }

    allowed = _mapping(payload.get("allowed_values"), "allowed_values")
    normalized_allowed: dict[str, dict[str, object]] = {}
    for field, spec in allowed.items():
        if not isinstance(spec, dict) or not isinstance(spec.get("values"), list):
            raise ProfileError(f"Allowed-values spec for {field} requires a values list")
        _check_keys(spec, {"values", "severity", "message", "case_sensitive"}, f"allowed values {field}")
        if not isinstance(spec.get("case_sensitive", True), bool):
            raise ProfileError(f"case_sensitive for {field} must be boolean")
        if any(not isinstance(value, (str, int, float, bool)) for value in spec["values"]):
            raise ProfileError(f"Allowed values for {field} must be scalar")
        normalized_allowed[str(field)] = {
            "values": [str(value) for value in spec["values"]],
            "severity": _severity(spec.get("severity"), "warning"),
            "message": str(spec.get("message") or f"{field} is outside the configured allowed values."),
            "case_sensitive": bool(spec.get("case_sensitive", True)),
        }

    paired = payload.get("paired_fields", [])
    if not isinstance(paired, list):
        raise ProfileError("paired_fields must be a list")
    normalized_pairs: list[dict[str, object]] = []
    for spec in paired:
        if not isinstance(spec, dict) or not isinstance(spec.get("fields"), list):
            raise ProfileError("Each paired_fields entry requires a fields list")
        _check_keys(spec, {"fields", "severity", "message"}, "paired fields")
        fields = _fields(spec["fields"], "paired fields")
        if len(fields) < 2:
            raise ProfileError("Paired field groups require at least two fields")
        normalized_pairs.append({
            "fields": fields,
            "severity": _severity(spec.get("severity"), "warning"),
            "message": str(spec.get("message") or f"Fields {', '.join(fields)} should be populated together."),
        })

    provenance = payload.get("provenance", {})
    if provenance is None:
        provenance = {}
    if not isinstance(provenance, dict):
        raise ProfileError("provenance must be an object")

    return ValidationProfile(
        name=name,
        version=version,
        description=str(payload.get("description", "")),
        provenance=provenance,
        required_fields=required_fields,
        patterns=normalized_patterns,
        ranges=normalized_ranges,
        allowed_values=normalized_allowed,
        paired_fields=normalized_pairs,
    )


def _text(record: Mapping[str, object], field: str) -> str:
    value = record.get(field)
    return "" if value is None else str(value).strip()


def validate_profile_record(
    record: Mapping[str, object],
    profile: ValidationProfile,
    row: int = 0,
) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []

    for field, severity in profile.required_fields.items():
        if not _text(record, field):
            issues.append(ValidationIssue(
                row, field, "profile_required", severity,
                f"{field} is required by profile {profile.name} {profile.version}.",
            ))

    for field, spec in profile.patterns.items():
        value = _text(record, field)
        if value and re.fullmatch(str(spec["pattern"]), value) is None:
            issues.append(ValidationIssue(
                row, field, "profile_pattern", str(spec["severity"]), str(spec["message"])
            ))

    for field, spec in profile.ranges.items():
        value = _text(record, field)
        if not value:
            continue
        violation = False
        try:
            number = float(value)
            minimum = spec["min"]
            maximum = spec["max"]
            violation = (
                not isfinite(number)
                or (minimum is not None and number < float(minimum))
                or (maximum is not None and number > float(maximum))
            )
        except ValueError:
            violation = True
        if violation:
            issues.append(ValidationIssue(
                row, field, "profile_range", str(spec["severity"]), str(spec["message"])
            ))

    for field, spec in profile.allowed_values.items():
        value = _text(record, field)
        if not value:
            continue
        allowed = list(spec["values"])
        if spec["case_sensitive"]:
            valid = value in allowed
        else:
            valid = value.casefold() in {str(item).casefold() for item in allowed}
        if not valid:
            issues.append(ValidationIssue(
                row, field, "profile_allowed_value",
                str(spec["severity"]), str(spec["message"]),
            ))

    for spec in profile.paired_fields:
        fields = list(spec["fields"])
        populated = [_text(record, field) != "" for field in fields]
        if any(populated) and not all(populated):
            issues.append(ValidationIssue(
                row, "+".join(fields), "profile_pair",
                str(spec["severity"]), str(spec["message"]),
            ))

    return issues
