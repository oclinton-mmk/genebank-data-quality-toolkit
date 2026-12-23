from genebank_quality.mcpd import validate_mcpd_record


def test_controlled_vocabularies_and_other_remarks():
    row = {
        "INSTCODE": "CIV001",
        "ACCENUMB": "A1",
        "GENUS": "Oryza",
        "SAMPSTAT": "999",
        "COLLSRC": "77",
        "STORAGE": "13; 40",
        "MLSSTAT": "7",
        "AVAILABLE": "2",
        "REMARKS": "",
    }
    codes = {i.code for i in validate_mcpd_record(row)}
    assert "remarks_required_for_other" in codes
    assert "collsrc_code" in codes
    assert "storage_separator_format" in codes
    assert "storage_code" in codes
    assert "mlsstat_code" in codes
    assert "available_code" in codes


def test_partial_dates_are_calendar_aware():
    good = {"INSTCODE": "CIV001", "ACCENUMB": "A1", "GENUS": "Oryza", "ACQDATE": "20260200"}
    bad = {"INSTCODE": "CIV001", "ACCENUMB": "A1", "GENUS": "Oryza", "ACQDATE": "20260231"}
    assert not [i for i in validate_mcpd_record(good) if i.code == "mcpd_date_format"]
    assert [i for i in validate_mcpd_record(bad) if i.code == "mcpd_date_format"]


def test_placeholders_flagged():
    row = {"INSTCODE": "CIV001", "ACCENUMB": "A1", "GENUS": "Oryza", "SPECIES": "unknown"}
    assert any(i.code == "placeholder_value" for i in validate_mcpd_record(row))
