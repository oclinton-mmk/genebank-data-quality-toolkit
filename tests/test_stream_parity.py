from genebank_quality.csvio import read_csv_rows
from genebank_quality.mcpd import validate_mcpd_records
from genebank_quality.streaming import validate_csv_stream
from genebank_quality.validators import validate_records


def _signature(issue):
    return (issue.row, issue.field, issue.code, issue.severity, issue.message)


def test_generic_stream_matches_in_memory(tmp_path):
    path = tmp_path / "g.csv"
    path.write_text(
        "accession_number,doi,species,quantity_g,viability_percent,available\n"
        "A,10.1/a,Oryza,1,90,true\n"
        "A,10.1/b,Oryza,-1,101,true\n",
        encoding="utf-8",
    )
    expected = validate_records(read_csv_rows(path))
    actual = []
    validate_csv_stream(path, profile="generic", emit=actual.append)
    assert sorted(map(_signature, expected)) == sorted(map(_signature, actual))


def test_mcpd_stream_matches_in_memory(tmp_path):
    path = tmp_path / "m.csv"
    path.write_text(
        "INSTCODE,ACCENUMB,GENUS,PUID\n"
        "CIV001,A1,Oryza,10.1/a\n"
        "CIV001,A1,Oryza,10.1/a\n",
        encoding="utf-8",
    )
    expected = validate_mcpd_records(read_csv_rows(path))
    actual = []
    validate_csv_stream(path, profile="mcpd", emit=actual.append)
    assert sorted(map(_signature, expected)) == sorted(map(_signature, actual))
