import json

from genebank_quality.profiles import ProfileError, load_profile, validate_profile_record


def test_custom_profile(tmp_path):
    path = tmp_path / "profile.json"
    path.write_text(json.dumps({
        "name": "strict",
        "version": "1",
        "required_fields": {"id": "error"},
        "patterns": {"code": {"pattern": "^[A-Z]{2}$"}},
        "ranges": {"score": {"min": 0, "max": 10}},
        "allowed_values": {"status": {"values": ["A", "B"]}},
        "paired_fields": [{"fields": ["lat", "lon"]}],
    }), encoding="utf-8")
    profile = load_profile(path)
    issues = validate_profile_record(
        {"id": "", "code": "aa", "score": "11", "status": "C", "lat": "1"},
        profile,
    )
    assert {i.code for i in issues} == {
        "profile_required", "profile_pattern", "profile_range",
        "profile_allowed_value", "profile_pair",
    }


def test_bad_regex_rejected(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({
        "name": "x", "version": "1",
        "patterns": {"a": {"pattern": "["}},
    }), encoding="utf-8")
    try:
        load_profile(path)
    except ProfileError:
        pass
    else:
        raise AssertionError("ProfileError expected")
