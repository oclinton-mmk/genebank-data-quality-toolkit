from genebank_quality.rules import get_rule, rule_catalogue


def test_rule_provenance():
    rule = get_rule("mcpd_required")
    assert rule is not None
    assert rule.authority == "Genesys"
    assert any(r["code"] == "instcode_format" for r in rule_catalogue("mcpd"))
