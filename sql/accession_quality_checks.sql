-- Generic accession-level quality-control checks. Adapt names to your schema.

SELECT * FROM accessions
WHERE accession_number IS NULL OR TRIM(accession_number) = '';

SELECT TRIM(accession_number) AS normalized_accession_number, COUNT(*) AS record_count
FROM accessions
WHERE accession_number IS NOT NULL
GROUP BY TRIM(accession_number)
HAVING COUNT(*) > 1;

SELECT * FROM accessions
WHERE species IS NULL OR TRIM(species) = '';
