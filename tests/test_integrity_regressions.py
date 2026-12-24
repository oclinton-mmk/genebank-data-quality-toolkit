"""Regression tests for source preservation and analytical integrity."""
import csv
import io
import json

import pytest

from genebank_quality.audit import create_audit_bundle
from genebank_quality.cli import main
from genebank_quality.csvio import CSVInputError, read_csv_rows
from genebank_quality.dataset_diff import diff_records
from genebank_quality.join_safety import analyze_key_join, analyze_record_join
from genebank_quality.output import OutputError
from genebank_quality.profiles import ProfileError, load_profile, validate_profile_record
from genebank_quality.reporting import issues_to_csv
from genebank_quality.validators import ValidationIssue, validate_record


@pytest.mark.parametrize("command", ["validate", "stream-validate", "coverage", "fingerprint", "audit"])
def test_cli_refuses_to_overwrite_source(tmp_path, command):
    source = tmp_path / "source.csv"
    original = b"accession_number,species\nA,Oryza\n"
    source.write_bytes(original)
    assert main([command, str(source), "-o", str(source)]) == 64
    assert source.read_bytes() == original


def test_hardlink_source_protected(tmp_path):
    source = tmp_path / "source.csv"
    source.write_text("a,b\n1,2\n")
    out = tmp_path / "alias.csv"
    out.hardlink_to(source)
    assert main(["validate", str(source), "-o", str(out)]) == 64
    assert source.read_text() == "a,b\n1,2\n"


@pytest.mark.parametrize("data", ['a,b\n1\n', 'a,b\n1,2,3\n', 'a,b\n1,"unclosed\n', 'a;b\n1\n'])
def test_malformed_csv_rejected(tmp_path, data):
    source = tmp_path / "source.csv"
    source.write_text(data)
    with pytest.raises(CSVInputError):
        read_csv_rows(source)


def test_stream_failure_preserves_prior_report(tmp_path):
    source = tmp_path / "source.csv"
    source.write_text("accession_number,species\nA,Oryza\nB\n")
    out = tmp_path / "report.jsonl"
    out.write_text("prior report")
    assert main(["stream-validate", str(source), "--delimiter", ",", "-o", str(out)]) == 64
    assert out.read_text() == "prior report"
    assert not list(tmp_path.glob(".genebank-quality-*"))


def test_join_blanks_and_hidden_multiplication():
    left = ["A", "B", None, " "]
    right = ["A", "A", ""]
    inner = analyze_key_join(left, right, "inner")
    outer = analyze_key_join(left, right, "left")
    assert inner.predicted_output_rows == 2
    assert inner.row_delta_vs_left == -2
    assert inner.excess_rows_from_multiplication == 1
    assert inner.risk == "medium"
    assert outer.predicted_output_rows == 5
    assert outer.blank_left_rows == 2
    assert outer.unmatched_left_rows == 3
    assert outer.unmatched_right_rows == 1


def test_header_only_join(tmp_path):
    left, right, out = [tmp_path / name for name in ("left.csv", "right.csv", "report.json")]
    left.write_text("id\n")
    right.write_text("id\nA\n")
    assert main(["join-check", "--left", str(left), "--right", str(right),
                 "--left-key", "id", "--right-key", "id", "-o", str(out)]) == 0
    assert json.loads(out.read_text())["predicted_output_rows"] == 0


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-Infinity", "1e999"])
def test_nonfinite_numeric_values_rejected(tmp_path, value):
    issues = validate_record({"accession_number": "A", "quantity_g": value, "viability_percent": value})
    assert {i.field for i in issues if i.severity == "error"} == {"quantity_g", "viability_percent"}
    config = tmp_path / "profile.json"
    config.write_text('{"name":"test","version":"1","ranges":{"x":{"min":0}}}')
    assert validate_profile_record({"x": value}, load_profile(config))[0].code == "profile_range"


@pytest.mark.parametrize("body", [
    '{"name":"x","version":"1","ranges":{"x":{"min":NaN}}}',
    '{"name":"x","version":"1","ragn es":{}}',
    '{"name":"x","name":"y","version":"1"}',
    '{"name":"x","version":"1","paired_fields":[{"fields":["a","a"]}]}',
    '{"name":"x","version":"1","allowed_values":{"x":{"values":["A"],"case_sensitive":"false"}}}',
])
def test_malformed_profiles_fail_closed(tmp_path, body):
    config = tmp_path / "profile.json"
    config.write_text(body)
    with pytest.raises(ProfileError):
        load_profile(config)


def test_diff_distinguishes_missing_column_and_empty_value():
    report = diff_records([{"id": "1"}], [{"id": "1", "x": ""}], key_fields=["id"], include_values=True)
    assert report.changed == 1
    assert report.changes[0].old_values == {}
    assert report.changes[0].new_values == {"x": ""}
    with pytest.raises(ValueError):
        diff_records([], [], key_fields=["id", "id"])


def test_audit_digest_mismatch_prevents_publication(tmp_path):
    source = tmp_path / "source.csv"
    source.write_text("a\n1\n")
    out = tmp_path / "audit.zip"
    with pytest.raises(OutputError):
        create_audit_bundle(source, [], [], "generic", out, expected_source_sha256="wrong")
    assert not out.exists()


def test_csv_formula_text_is_neutralized():
    issue = ValidationIssue(0, "=1+1", "test", "warning", "\t=1+1")
    report = next(csv.DictReader(io.StringIO(issues_to_csv([issue]))))
    assert report["field"] == "'=1+1"
    assert report["message"] == "'\t=1+1"

def test_composite_keys_do_not_collide():
    left = [{"inst": "A|B", "id": "C"}, {"inst": "A", "id": "B|C"}]
    right = [{"institution": "A", "accession": "B|C"}] * 2
    report = analyze_record_join(left, right, left_fields=["inst", "id"],
                                 right_fields=["institution", "accession"])
    assert report.matched_keys == 1
    assert report.excess_rows_from_multiplication == 1
    assert report.risk == "medium"
    assert report.unmatched_left_rows == 1
