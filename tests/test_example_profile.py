from pathlib import Path

from genebank_quality.csvio import read_csv_rows
from genebank_quality.profiles import load_profile, validate_profile_record

ROOT = Path(__file__).resolve().parents[1]


def test_example_profile_is_loadable_and_flags_bad_row():
    profile = load_profile(ROOT / "examples/profile_strict_inventory.json")
    rows = read_csv_rows(ROOT / "examples/custom_profile_data.csv")
    good = validate_profile_record(rows[0], profile, row=0)
    bad = validate_profile_record(rows[1], profile, row=1)
    assert good == []
    codes = {issue.code for issue in bad}
    assert {
        "profile_required",
        "profile_pattern",
        "profile_range",
        "profile_allowed_value",
    } <= codes
