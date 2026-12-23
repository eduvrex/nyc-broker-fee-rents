-- Month by month: yearly rent growth in New York and in each comparison group,
-- and the gap between them. Comparing with the same month a year earlier removes the seasons.
WITH growth AS (
    SELECT g.group_name, now.month, now.region_id,
           100 * (LN(now.rent) - LN(ago.rent)) AS yearly_growth
    FROM groups g
    JOIN rents now ON now.region_id = g.region_id
    JOIN rents ago ON ago.region_id = now.region_id
                  AND ago.month = STRFTIME('%Y-%m', now.month || '-01', '-1 year')
    WHERE g.group_name IN ('nyc', 'nearby', 'large_us')
),
by_group AS (
    SELECT month,
           AVG(CASE WHEN group_name = 'nyc'      THEN yearly_growth END) AS nyc,
           AVG(CASE WHEN group_name = 'nearby'   THEN yearly_growth END) AS nearby,
           AVG(CASE WHEN group_name = 'large_us' THEN yearly_growth END) AS large_us
    FROM growth GROUP BY month
)
SELECT month, nyc, nearby, large_us, nyc - nearby AS gap_nearby, nyc - large_us AS gap_large_us
FROM by_group
WHERE month >= '2019-01'
ORDER BY month;
