import pytest

from genebank_quality.csvio import CSVInputError, read_csv_rows


def test_semicolon_sniffing(tmp_path):
    path = tmp_path / "x.csv"
    path.write_text("a;b\n1;2\n", encoding="utf-8")
    assert read_csv_rows(path) == [{"a": "1", "b": "2"}]


def test_duplicate_headers_rejected(tmp_path):
    path = tmp_path / "x.csv"
    path.write_text("a,a\n1,2\n", encoding="utf-8")
    with pytest.raises(CSVInputError):
        read_csv_rows(path)
