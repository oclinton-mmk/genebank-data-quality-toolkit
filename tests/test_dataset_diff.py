import pytest

from genebank_quality.dataset_diff import diff_records


def test_diff_composite_key_without_values_by_default():
    old = [
        {"INSTCODE": "CIV001", "ACCENUMB": "A1", "GENUS": "Oryza", "SPECIES": "sativa"},
        {"INSTCODE": "CIV001", "ACCENUMB": "A2", "GENUS": "Oryza", "SPECIES": "barthii"},
    ]
    new = [
        {"INSTCODE": "CIV001", "ACCENUMB": "A1", "GENUS": "Oryza", "SPECIES": "glaberrima"},
        {"INSTCODE": "CIV001", "ACCENUMB": "A3", "GENUS": "Oryza", "SPECIES": "sativa"},
    ]
    report = diff_records(old, new, key_fields=["INSTCODE", "ACCENUMB"])
    assert (report.added, report.removed, report.changed, report.unchanged) == (1, 1, 1, 0)
    assert report.changes[0].changed_fields == ["SPECIES"]
    assert report.changes[0].old_values is None


def test_diff_values_are_opt_in():
    old = [{"id": "1", "v": "a"}]
    new = [{"id": "1", "v": "b"}]
    report = diff_records(old, new, key_fields=["id"], include_values=True)
    assert report.changes[0].old_values == {"v": "a"}
    assert report.changes[0].new_values == {"v": "b"}


def test_duplicate_keys_rejected():
    rows = [{"id": "1"}, {"id": "1"}]
    with pytest.raises(ValueError):
        diff_records(rows, rows[:1], key_fields=["id"])
