import json
from pathlib import Path

from genebank_quality.sarif import issues_to_sarif
from genebank_quality.validators import ValidationIssue


def test_sarif_contains_rule_and_csv_location():
    issue = ValidationIssue(2, "INSTCODE", "instcode_format", "warning", "Bad institute code")
    payload = json.loads(issues_to_sarif([issue], Path("data.csv")))
    run = payload["runs"][0]
    assert payload["version"] == "2.1.0"
    assert run["results"][0]["ruleId"] == "instcode_format"
    assert run["results"][0]["locations"][0]["physicalLocation"]["region"]["startLine"] == 4
    assert run["tool"]["driver"]["rules"][0]["helpUri"].startswith("https://")
