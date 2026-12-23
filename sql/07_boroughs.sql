-- ZIP codes in each borough against nearby ZIP codes. Descriptive only.
WITH by_group AS (
    SELECT g.group_name, COUNT(*) AS zip_codes, AVG(c.change) AS avg_change
    FROM changes c JOIN groups g USING (region_id)
    WHERE c.test = 'main' AND g.group_name LIKE 'zip_%'
    GROUP BY g.group_name
)
SELECT REPLACE(b.group_name, 'zip_', '') AS area, b.zip_codes, b.avg_change,
       b.avg_change - n.avg_change AS change_minus_nearby
FROM by_group b CROSS JOIN by_group n
WHERE n.group_name = 'zip_nearby'
ORDER BY change_minus_nearby DESC;
