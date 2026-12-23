from genebank_quality.reporting import issues_to_csv, issues_to_json, render_html_report
from genebank_quality.validators import ValidationIssue


def test_report_formats():
    issues = [ValidationIssue(0, "ACCENUMB", "required", "error", "Missing")]
    assert '"severity": "error"' in issues_to_json(issues)
    assert "ACCENUMB" in issues_to_csv(issues)
    report = render_html_report(issues, 1)
    assert "Genebank Data Quality Report" in report
    assert "ACCENUMB" in report
