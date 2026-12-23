-- Step 2: New York's change minus the average change of each comparison group.
-- sd is the spread of the comparison cities' own changes; analyze.py turns it into a 95% range.
WITH measures AS (
    SELECT test, region_id, 'plain' AS version, change AS value FROM changes
    UNION ALL
    SELECT test, region_id, 'trend_adjusted', change_vs_trend FROM changes
    WHERE change_vs_trend IS NOT NULL
),
nyc AS (
    SELECT m.test, m.version, m.value
    FROM measures m JOIN groups g USING (region_id)
    WHERE g.group_name = 'nyc'
),
comparison AS (
    SELECT m.test, m.version, g.group_name,
           COUNT(*)     AS cities,
           AVG(m.value) AS mean,
           SQRT((SUM(m.value * m.value) - COUNT(*) * AVG(m.value) * AVG(m.value))
                / (COUNT(*) - 1)) AS sd
    FROM measures m JOIN groups g USING (region_id)
    WHERE g.group_name IN ('nearby', 'nearby_without_jc_hoboken', 'closest_to_manhattan', 'large_us')
    GROUP BY m.test, m.version, g.group_name
)
SELECT c.test, c.version, c.group_name, c.cities,
       n.value          AS nyc_change,
       c.mean           AS comparison_change,
       n.value - c.mean AS effect,
       c.sd
FROM comparison c JOIN nyc n USING (test, version)
ORDER BY c.test, c.version, c.group_name;
