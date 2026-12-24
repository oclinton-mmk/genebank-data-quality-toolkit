"""Command-line interface for the toolkit."""

from __future__ import annotations

import argparse
import json
import sys
from contextlib import nullcontext
from dataclasses import asdict
from pathlib import Path

from .audit import create_audit_bundle, sha256_file
from .coverage import dataset_coverage
from .csvio import CSVInputError, read_csv_rows, read_csv_header
from .join_safety import analyze_record_join
from .dataset_diff import diff_records
from .mcpd import validate_mcpd_records
from .output import OutputError, atomic_output, ensure_distinct_output
from .profiles import ProfileError, load_profile, validate_profile_record
from .reporting import issues_to_csv, issues_to_json, render_html_report, summarize_issues
from .sarif import issues_to_sarif
from .rules import rules_json
from .streaming import validate_csv_stream
from .validators import validate_records


def _emit(content: str, output: Path | None) -> None:
    if output:
        with atomic_output(output) as staged:
            staged.write_text(content, encoding="utf-8")
    else:
        print(content)


def _validate_rows(
    rows: list[dict[str, object]],
    profile: str,
    config: Path | None = None,
):
    if config is not None:
        custom = load_profile(config)
        issues = []
        for row_number, row in enumerate(rows):
            issues.extend(validate_profile_record(row, custom, row=row_number))
        return issues, f"custom:{custom.name}:{custom.version}"
    if profile == "mcpd":
        return validate_mcpd_records(rows), "mcpd"
    return validate_records(rows), "generic"


def cmd_validate(args: argparse.Namespace) -> int:
    rows = read_csv_rows(args.input, args.delimiter)
    issues, _ = _validate_rows(rows, args.profile, args.config)
    if args.format == "json":
        content = issues_to_json(issues)
    elif args.format == "csv":
        content = issues_to_csv(issues)
    elif args.format == "html":
        content = render_html_report(issues, len(rows))
    elif args.format == "sarif":
        content = issues_to_sarif(issues, args.input)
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


def cmd_stream_validate(args: argparse.Namespace) -> int:
    custom = load_profile(args.config) if args.config else None
    profile = "custom" if custom else args.profile
    destination = atomic_output(args.output) if args.output else nullcontext(None)
    with destination as staged:
        stream = staged.open("w", encoding="utf-8") if staged else nullcontext(sys.stdout)
        with stream as target:
            def emit_issue(issue) -> None:
                payload = {"type": "issue", **asdict(issue)}
                target.write(json.dumps(payload, ensure_ascii=False) + "\n")

            summary = validate_csv_stream(
                args.input, profile=profile, custom_profile=custom,
                delimiter=args.delimiter, emit=emit_issue, temp_dir=args.temp_dir,
            )
            target.write(json.dumps(
                {"type": "summary", **summary.to_dict()}, ensure_ascii=False,
            ) + "\n")
    return 1 if summary.errors else 0


def cmd_coverage(args: argparse.Namespace) -> int:
    rows = read_csv_rows(args.input, args.delimiter)
    _emit(json.dumps(dataset_coverage(rows), indent=2), args.output)
    return 0


def cmd_join_check(args: argparse.Namespace) -> int:
    left = read_csv_rows(args.left, args.left_delimiter, coerce_booleans=False)
    right = read_csv_rows(args.right, args.right_delimiter, coerce_booleans=False)
    missing_left = set(args.left_key) - set(read_csv_header(args.left, args.left_delimiter))
    missing_right = set(args.right_key) - set(read_csv_header(args.right, args.right_delimiter))
    if missing_left or missing_right:
        raise CSVInputError(f"Missing join columns: left={sorted(missing_left)}, right={sorted(missing_right)}")
    try:
        report = analyze_record_join(
            left, right, left_fields=args.left_key, right_fields=args.right_key,
            join_type=args.join_type,
        )
    except ValueError as exc:
        raise CSVInputError(str(exc)) from exc
    _emit(json.dumps({**report.to_dict(), "left_key_fields": args.left_key,
                     "right_key_fields": args.right_key}, indent=2), args.output)
    return 2 if report.risk == "high" else 0


def cmd_diff(args: argparse.Namespace) -> int:
    for path, delimiter in ((args.old, args.old_delimiter), (args.new, args.new_delimiter)):
        missing = set(args.key) - set(read_csv_header(path, delimiter))
        if missing:
            raise CSVInputError(f"Missing key columns in {path}: {sorted(missing)}")
    old_rows = read_csv_rows(args.old, args.old_delimiter, coerce_booleans=False)
    new_rows = read_csv_rows(args.new, args.new_delimiter, coerce_booleans=False)
    try:
        report = diff_records(
            old_rows,
            new_rows,
            key_fields=args.key,
            ignore_fields=set(args.ignore or []),
            include_values=args.include_values,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 65
    _emit(json.dumps(report.to_dict(), indent=2, ensure_ascii=False), args.output)
    return 0


def cmd_fingerprint(args: argparse.Namespace) -> int:
    _emit(sha256_file(args.input), args.output)
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    source_digest = sha256_file(args.input)
    rows = read_csv_rows(args.input, args.delimiter)
    issues, resolved_profile = _validate_rows(rows, args.profile, None)
    create_audit_bundle(
        source=args.input,
        records=rows,
        issues=issues,
        profile=resolved_profile,
        output=args.output,
        expected_source_sha256=source_digest,
    )
    return 1 if any(issue.severity == "error" for issue in issues) else 0


def cmd_rules(args: argparse.Namespace) -> int:
    _emit(rules_json(args.scope), args.output)
    return 0


def _add_delimiter(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--delimiter",
        default=None,
        help=r"CSV delimiter: auto (default), ',', ';', '|', or '\t'.",
    )


def _add_profile_options(parser: argparse.ArgumentParser, custom: bool = True) -> None:
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--profile", choices=("generic", "mcpd"), default="generic")
    if custom:
        group.add_argument("--config", type=Path, help="Path to a custom JSON validation profile.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="genebank-quality",
        description="Audit genebank data quality before import, publication, or analysis.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate", help="Validate a CSV file in memory.")
    validate.add_argument("input", type=Path)
    _add_profile_options(validate, custom=True)
    _add_delimiter(validate)
    validate.add_argument("--format", choices=("text", "json", "csv", "html", "sarif"), default="text")
    validate.add_argument("-o", "--output", type=Path)
    validate.set_defaults(func=cmd_validate)

    stream = sub.add_parser(
        "stream-validate",
        help="Validate a large CSV with bounded memory and disk-backed duplicate indexing.",
    )
    stream.add_argument("input", type=Path)
    _add_profile_options(stream, custom=True)
    _add_delimiter(stream)
    stream.add_argument("-o", "--output", type=Path, help="JSONL output file; defaults to stdout.")
    stream.add_argument(
        "--temp-dir",
        type=Path,
        help="Directory for the temporary SQLite duplicate index; use an encrypted local volume for sensitive identifiers.",
    )
    stream.set_defaults(func=cmd_stream_validate)

    coverage = sub.add_parser(
        "coverage", help="Calculate transparent MCPD field coverage."
    )
    coverage.add_argument("input", type=Path)
    _add_delimiter(coverage)
    coverage.add_argument("-o", "--output", type=Path)
    coverage.set_defaults(func=cmd_coverage)

    join = sub.add_parser(
        "join-check", help="Predict join cardinality and row multiplication."
    )
    join.add_argument("--left", type=Path, required=True)
    join.add_argument("--right", type=Path, required=True)
    join.add_argument("--left-key", required=True, action="append", help="Key column; repeat for composite keys.")
    join.add_argument("--right-key", required=True, action="append", help="Key column; repeat in corresponding order.")
    join.add_argument("--join-type", choices=("inner", "left"), default="inner")
    join.add_argument("--left-delimiter", default=None)
    join.add_argument("--right-delimiter", default=None)
    join.add_argument("-o", "--output", type=Path)
    join.set_defaults(func=cmd_join_check)

    diff = sub.add_parser(
        "diff", help="Compare two dataset snapshots by one or more stable key fields."
    )
    diff.add_argument("--old", type=Path, required=True)
    diff.add_argument("--new", type=Path, required=True)
    diff.add_argument("--key", action="append", required=True, help="Key field; repeat for a composite key.")
    diff.add_argument("--ignore", action="append", help="Field to exclude from change detection; repeat as needed.")
    diff.add_argument("--include-values", action="store_true", help="Include changed old/new values; off by default for safer output.")
    diff.add_argument("--old-delimiter", default=None)
    diff.add_argument("--new-delimiter", default=None)
    diff.add_argument("-o", "--output", type=Path)
    diff.set_defaults(func=cmd_diff)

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
    _add_profile_options(audit, custom=False)
    _add_delimiter(audit)
    audit.add_argument("-o", "--output", type=Path, required=True)
    audit.set_defaults(func=cmd_audit)

    rules = sub.add_parser(
        "rules", help="Export the machine-readable validation rule catalogue."
    )
    rules.add_argument("--scope", choices=("generic", "mcpd", "custom-profile"))
    rules.add_argument("-o", "--output", type=Path)
    rules.set_defaults(func=cmd_rules)

    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
        if getattr(args, "output", None):
            ensure_distinct_output(args.output, *(getattr(args, name, None)
                for name in ("input", "config", "left", "right", "old", "new")))
        return args.func(args)
    except (CSVInputError, ProfileError, OutputError, OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 64


if __name__ == "__main__":
    raise SystemExit(main())
