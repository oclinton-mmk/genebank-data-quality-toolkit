from genebank_quality.validators import validate_record, validate_records


def test_valid_record_has_no_issues():
    record={'accession_number':'GBK-0001','doi':'10.18730/example','species':'Oryza glaberrima','quantity_g':10,'viability_percent':90,'available':True}
    assert validate_record(record) == []


def test_out_of_range_and_availability_conflict():
    record={'accession_number':'GBK-0002','species':'Oryza sativa','quantity_g':0,'viability_percent':101,'available':True}
    codes={issue.code for issue in validate_record(record)}
    assert 'out_of_range' in codes
    assert 'availability_quantity_conflict' in codes


def test_duplicate_accessions_are_flagged():
    rows=[{'accession_number':'GBK-1','species':'Oryza sativa'},{'accession_number':' GBK-1 ','species':'Oryza sativa'}]
    issues=validate_records(rows)
    assert len([i for i in issues if i.code=='duplicate_accession_number']) == 2
