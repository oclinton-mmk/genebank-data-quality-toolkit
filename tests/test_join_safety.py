from genebank_quality.join_safety import analyze_key_join


def test_one_to_one_join():
    report = analyze_key_join(["A", "B"], ["A", "B"], "inner")
    assert report.cardinality == "one-to-one"
    assert report.predicted_output_rows == 2
    assert report.risk == "low"


def test_many_to_many_is_high_risk():
    report = analyze_key_join(["A", "A", "B"], ["A", "A", "A", "C"], "inner")
    assert report.cardinality == "many-to-many"
    assert report.predicted_output_rows == 6
    assert report.many_to_many_keys["A"]["product"] == 6
    assert report.risk == "high"


def test_left_join_predicts_unmatched_left_rows():
    report = analyze_key_join(["A", "B"], ["A"], "left")
    assert report.predicted_output_rows == 2
