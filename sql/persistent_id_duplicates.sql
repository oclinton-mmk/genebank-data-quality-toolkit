-- Detect repeated DOI values after common presentation differences are removed.
WITH normalized AS (
  SELECT accession_number,
         LOWER(TRIM(REPLACE(REPLACE(REPLACE(doi,'https://doi.org/',''),'http://doi.org/',''),'doi:',''))) AS normalized_doi
  FROM accessions
  WHERE doi IS NOT NULL AND TRIM(doi) <> ''
)
SELECT normalized_doi, COUNT(*) AS record_count
FROM normalized
GROUP BY normalized_doi
HAVING COUNT(*) > 1;
