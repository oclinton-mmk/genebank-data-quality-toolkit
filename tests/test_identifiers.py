from genebank_quality.identifiers import normalize_accession_number, normalize_doi


def test_accession_normalization_is_conservative():
    assert normalize_accession_number('  GBK   001  ') == 'GBK 001'
    assert normalize_accession_number('gbk-001') == 'gbk-001'


def test_doi_normalization():
    assert normalize_doi('https://doi.org/10.18730/ABC') == '10.18730/abc'
    assert normalize_doi('DOI:10.18730/ABC') == '10.18730/abc'
