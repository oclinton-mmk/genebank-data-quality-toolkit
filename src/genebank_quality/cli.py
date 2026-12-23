"""Command-line interface for the toolkit."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from .audit import create_audit_bundle, sha256_file
from .coverage import dataset_coverage
from .join_safety import analyze_key_join
from .mcpd import validate_mcpd_records
from .reporting import issues_to_csv, issues_to_json, render_html_report, summarize_issues
from .validators import validate_records


def _read_csv(path: Path) -> list[dict[str, object]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        if "available" in row:
            value = str(row["available"]).strip().lower()
            if value in {"true", "1", "yes"}:
                row["available"] = True
            elif value in {"false", "0", "no"}:
                row["available"] = False
    return rows


def _emit(content: str, output: Path | None) -> None:
    if output:
        output.write_text(content, encoding="utf-8")
    else:
        print(content)


def cmd_validate(args: argparse.Namespace) -> int:
    rows = _read_csv(args.input)
    issues = (
        validate_mcpd_records(rows)
        if args.profile == "mcpd"
        else validate_records(rows)
    )
    if args.format == "json":
        content = issues_to_json(issues)
    elif args.format == "csv":
        content = issues_to_csv(issues)
    elif args.format == "html":
        content = render_html_report(issues, len(rows))
    else:
        summary = summarize_issues(issues)
        lines = [
            f"records={len(rows)} issues={summary['total']} "
            f"errors={summary['by_severity'].get('error', 0)} "
            f"warnings={summary['by_severity'].get('warning', 0)}"
        ]
        lines.extend(
            f"row={i.row + 2} {i.severity.upper()} {i.field} {i.code}: {i.message}"
            for i in issues
        )
        content = "\n".join(lines)
    _emit(content, args.output)
    return 1 if any(issue.severity == "error" for issue in issues) else 0


def cmd_coverage(args: argparse.Namespace) -> int:
    rows = _read_csv(args.input)
    _emit(json.dumps(dataset_coverage(rows), indent=2), args.output)
    return 0


def cmd_join_check(args: argparse.Namespace) -> int:
    left = _read_csv(args.left)
    right = _read_csv(args.right)
    if args.left_key not in (left[0] if left else {}):
        raise SystemExit(f"Left key not found: {args.left_key}")
    if args.right_key not in (right[0] if right else {}):
        raise SystemExit(f"Right key not found: {args.right_key}")
    report = analyze_key_join(
        [row.get(args.left_key) for row in left],
        [row.get(args.right_key) for row in right],
        join_type=args.join_type,
    )
    _emit(json.dumps(report.to_dict(), indent=2), args.output)
    return 2 if report.risk == "high" else 0


def cmd_fingerprint(args: argparse.Namespace) -> int:
    _emit(sha256_file(args.input), args.output)
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    rows = _read_csv(args.input)
    issues = (
        validate_mcpd_records(rows)
        if args.profile == "mcpd"
        else validate_records(rows)
    )
    create_audit_bundle(
        source=args.input,
        records=rows,
        issues=issues,
        profile=args.profile,
        output=args.output,
    )
    return 1 if any(issue.severity == "error" for issue in issues) else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="genebank-quality",
        description="Audit genebank data quality before import, publication, or analysis.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate", help="Validate a CSV file.")
    validate.add_argument("input", type=Path)
    validate.add_argument("--profile", choices=("generic", "mcpd"), default="generic")
    validate.add_argument("--format", choices=("text", "json", "csv", "html"), default="text")
    validate.add_argument("-o", "--output", type=Path)
    validate.set_defaults(func=cmd_validate)

    coverage = sub.add_parser(
        "coverage", help="Calculate transparent MCPD field coverage."
    )
    coverage.add_argument("input", type=Path)
    coverage.add_argument("-o", "--output", type=Path)
    coverage.set_defaults(func=cmd_coverage)

    join = sub.add_parser(
        "join-check", help="Predict join cardinality and row multiplication."
    )
    join.add_argument("--left", type=Path, required=True)
    join.add_argument("--right", type=Path, required=True)
    join.add_argument("--left-key", required=True)
    join.add_argument("--right-key", required=True)
    join.add_argument("--join-type", choices=("inner", "left"), default="inner")
    join.add_argument("-o", "--output", type=Path)
    join.set_defaults(func=cmd_join_check)

    fingerprint = sub.add_parser(
        "fingerprint", help="Calculate the SHA-256 fingerprint of a file."
    )
    fingerprint.add_argument("input", type=Path)
    fingerprint.add_argument("-o", "--output", type=Path)
    fingerprint.set_defaults(func=cmd_fingerprint)

    audit = sub.add_parser(
        "audit", help="Create a provenance-aware validation audit ZIP."
    )
    audit.add_argument("input", type=Path)
    audit.add_argument("--profile", choices=("generic", "mcpd"), default="generic")
    audit.add_argument("-o", "--output", type=Path, required=True)
    audit.set_defaults(func=cmd_audit)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
