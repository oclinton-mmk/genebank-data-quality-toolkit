"""Validation issue serialization and self-contained HTML reporting."""

from __future__ import annotations
import csv
import html
import io
import json
from collections import Counter
from dataclasses import asdict
from .validators import ValidationIssue


def summarize_issues(issues: list[ValidationIssue]) -> dict[str, object]:
    severity = Counter(issue.severity for issue in issues)
    codes = Counter(issue.code for issue in issues)
    return {
        "total": len(issues),
        "by_severity": dict(sorted(severity.items())),
        "by_code": dict(sorted(codes.items())),
    }


def issues_to_json(issues: list[ValidationIssue]) -> str:
    return json.dumps([asdict(issue) for issue in issues], indent=2, ensure_ascii=False)


def issues_to_csv(issues: list[ValidationIssue]) -> str:
    stream = io.StringIO()
    writer = csv.DictWriter(
        stream, fieldnames=["row", "field", "code", "severity", "message"]
    )
    writer.writeheader()
    for issue in issues:
        row = asdict(issue)
        # CSV is often opened in spreadsheet software. Keep formula-like
        # user-controlled text inert; JSON preserves the original strings.
        for field, value in row.items():
            if isinstance(value, str) and (
                value.startswith(("\t", "\r", "\n")) or
                value.lstrip().startswith(("=", "+", "-", "@"))
            ):
                row[field] = "'" + value
        writer.writerow(row)
    return stream.getvalue()


def render_html_report(
    issues: list[ValidationIssue],
    record_count: int,
    title: str = "Genebank Data Quality Report",
) -> str:
    summary = summarize_issues(issues)
    errors = summary["by_severity"].get("error", 0)
    warnings = summary["by_severity"].get("warning", 0)
    rows = "\n".join(
        "<tr>"
        f"<td>{issue.row + 2}</td>"
        f"<td>{html.escape(issue.severity)}</td>"
        f"<td>{html.escape(issue.field)}</td>"
        f"<td>{html.escape(issue.code)}</td>"
        f"<td>{html.escape(issue.message)}</td>"
        "</tr>"
        for issue in issues
    ) or '<tr><td colspan="5">No issues found.</td></tr>'

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<style>
body{{font-family:Arial,sans-serif;max-width:1180px;margin:40px auto;padding:0 20px;color:#1f2937}}
.cards{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:24px 0}}
.card{{border:1px solid #d1d5db;border-radius:12px;padding:16px}}
.value{{font-size:30px;font-weight:700;margin-top:6px}}
table{{border-collapse:collapse;width:100%;font-size:14px}}
th,td{{border-bottom:1px solid #e5e7eb;padding:10px;text-align:left;vertical-align:top}}
th{{position:sticky;top:0;background:#f9fafb}}
.note{{color:#6b7280}}
@media(max-width:700px){{.cards{{grid-template-columns:1fr 1fr}}}}
</style>
</head>
<body>
<h1>{html.escape(title)}</h1>
<p class="note">Generated locally from validation results. No data is transmitted by this report.</p>
<div class="cards">
<div class="card">Records<div class="value">{record_count}</div></div>
<div class="card">Issues<div class="value">{summary["total"]}</div></div>
<div class="card">Errors<div class="value">{errors}</div></div>
<div class="card">Warnings<div class="value">{warnings}</div></div>
</div>
<table>
<thead><tr><th>CSV row</th><th>Severity</th><th>Field</th><th>Code</th><th>Message</th></tr></thead>
<tbody>{rows}</tbody>
</table>
</body>
</html>"""
