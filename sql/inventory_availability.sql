-- Example consistency checks for seed inventory status.
SELECT * FROM inventory WHERE available = TRUE AND quantity_g <= 0;

SELECT * FROM inventory
WHERE viability_percent IS NOT NULL
  AND (viability_percent < 0 OR viability_percent > 100);

SELECT COUNT(*) AS inventory_records,
       SUM(CASE WHEN available = TRUE THEN 1 ELSE 0 END) AS available_records,
       SUM(CASE WHEN quantity_g > 0 THEN 1 ELSE 0 END) AS positive_quantity_records,
       SUM(CASE WHEN viability_percent BETWEEN 0 AND 100 THEN 1 ELSE 0 END) AS valid_viability_records
FROM inventory;
