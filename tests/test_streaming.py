from genebank_quality.streaming import validate_csv_stream


def test_stream_generic_duplicates(tmp_path):
    path = tmp_path / "x.csv"
    path.write_text(
        "accession_number,doi,species\n"
        "A,10.1/x,Oryza\n"
        "A,10.1/y,Oryza\n",
        encoding="utf-8",
    )
    seen = []
    summary = validate_csv_stream(path, profile="generic", emit=seen.append)
    assert summary.records == 2
    assert summary.duplicate_issues == 2
    assert len([i for i in seen if i.code == "duplicate_accession_number"]) == 2


def test_stream_mcpd_duplicates(tmp_path):
    path = tmp_path / "x.csv"
    path.write_text(
        "INSTCODE,ACCENUMB,GENUS,PUID\n"
        "CIV001,A1,Oryza,10.1/a\n"
        "CIV001,A1,Oryza,10.1/a\n",
        encoding="utf-8",
    )
    seen = []
    summary = validate_csv_stream(path, profile="mcpd", emit=seen.append)
    assert summary.records == 2
    assert summary.duplicate_issues == 4
