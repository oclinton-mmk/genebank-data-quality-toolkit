from genebank_quality.coverage import dataset_coverage, record_coverage
from genebank_quality.mcpd import validate_mcpd_record, validate_mcpd_records


def test_minimum_mcpd_profile():
    row = {"INSTCODE": "CIV001", "ACCENUMB": "ABC-1", "GENUS": "Oryza", "SPECIES": "sativa"}
    assert validate_mcpd_record(row) == []


def test_mcpd_format_issues():
    row = {
        "INSTCODE": "civ-1", "ACCENUMB": "ABC-1", "GENUS": "oryza",
        "SPECIES": "Sativa", "ORIGCTY": "CI", "ACQDATE": "2026-12-23",
        "DECLATITUDE": "95", "DECLONGITUDE": "-4",
    }
    codes = {i.code for i in validate_mcpd_record(row)}
    expected = {
        "instcode_format", "genus_case", "species_case",
        "country_code_format", "mcpd_date_format", "latitude_range",
    }
    assert expected <= codes


def test_duplicate_institute_accession():
    rows = [
        {"INSTCODE": "CIV001", "ACCENUMB": "A1", "GENUS": "Oryza"},
        {"INSTCODE": "CIV001", "ACCENUMB": "A1", "GENUS": "Oryza"},
    ]
    issues = validate_mcpd_records(rows)
    assert len([i for i in issues if i.code == "duplicate_institute_accession"]) == 2


def test_coverage_is_explicitly_not_pdci():
    row = {"INSTCODE": "CIV001", "ACCENUMB": "A1", "GENUS": "Oryza"}
    score = record_coverage(row)
    report = dataset_coverage([row])
    assert 0 < score < 100
    assert "not the Genesys PDCI" in report["note"]
