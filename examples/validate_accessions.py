"""Run validation against bundled synthetic accession data."""
from __future__ import annotations
import csv
from pathlib import Path
from genebank_quality.validators import validate_records


def parse_bool(value: str) -> bool | None:
    value=value.strip().lower()
    if value in {"true","1","yes"}: return True
    if value in {"false","0","no"}: return False
    return None

path=Path(__file__).with_name("synthetic_accessions.csv")
with path.open(newline="",encoding="utf-8") as handle:
    rows=list(csv.DictReader(handle))
for row in rows:
    row["available"]=parse_bool(row.get("available",""))
issues=validate_records(rows)
print(f"Checked {len(rows)} records; found {len(issues)} issues.")
for issue in issues:
    print(f"row={issue.row+2} severity={issue.severity} field={issue.field} code={issue.code} message={issue.message}")
