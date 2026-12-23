-- One tidy table for Tableau: one row per place and month.
SELECT r.month || '-01' AS month,
       g.name           AS place,
       g.state          AS state,
       CASE x.group_name WHEN 'nyc'      THEN 'New York City'
                         WHEN 'nearby'   THEN 'Nearby cities'
                         ELSE 'Large U.S. cities' END AS comparison_group,
       ROUND(r.rent, 2) AS rent_usd,
       ROUND(100 * r.rent / b.base_rent, 2) AS rent_index,          -- 100 = average, June 2024 to May 2025
       ROUND(100 * (r.rent / ago.rent - 1), 2) AS yearly_growth_pct,
       CASE WHEN r.month < '2025-06' THEN 'Before the law'
            WHEN r.month < '2025-09' THEN 'Changeover (June to August 2025)'
            ELSE 'After the law' END AS period
FROM groups x
JOIN regions g USING (region_id)
JOIN rents r USING (region_id)
JOIN (SELECT region_id, AVG(rent) AS base_rent FROM rents
      WHERE month BETWEEN '2024-06' AND '2025-05' GROUP BY region_id) b USING (region_id)
LEFT JOIN rents ago ON ago.region_id = r.region_id
                   AND ago.month = STRFTIME('%Y-%m', r.month || '-01', '-1 year')
WHERE x.group_name IN ('nyc', 'nearby', 'large_us') AND r.month >= '2019-01'
ORDER BY comparison_group, place, r.month;
