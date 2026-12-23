import json
import zipfile

from genebank_quality.audit import create_audit_bundle, sha256_file
from genebank_quality.validators import ValidationIssue


def test_sha256_file(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("a,b\n1,2\n", encoding="utf-8")
    assert len(sha256_file(path)) == 64


def test_audit_bundle_excludes_raw_source(tmp_path):
    source = tmp_path / "input.csv"
    source.write_text(
        "INSTCODE,ACCENUMB,GENUS\nCIV999,A1,Oryza\n",
        encoding="utf-8",
    )
    output = tmp_path / "audit.zip"
    rows = [{"INSTCODE": "CIV999", "ACCENUMB": "A1", "GENUS": "Oryza"}]
    issues = [ValidationIssue(0, "TEST", "demo", "warning", "Example")]
    manifest = create_audit_bundle(source, rows, issues, "mcpd", output)

    with zipfile.ZipFile(output) as archive:
        names = set(archive.namelist())
        expected = {
            "manifest.json", "issues.json", "issues.csv",
            "report.html", "coverage.json",
        }
        assert expected <= names
        assert source.name not in names
        stored = json.loads(archive.read("manifest.json"))
        assert stored["source_sha256"] == manifest["source_sha256"]
        assert stored["raw_source_included"] is False
