-- Which New York City and nearby ZIP codes does Zillow cover, and for how long?
SELECT CASE WHEN county IN ('New York County','Kings County','Queens County',
                            'Bronx County','Richmond County') AND state = 'NY'
            THEN 'New York City' ELSE 'Rest of metro area' END AS area,
       county,
       COUNT(*)                                       AS zip_codes_in_file,
       SUM(months_since_2018 = all_2018)              AS complete_since_jan_2018,
       SUM(months_since_2023 = all_2023)              AS complete_since_jun_2023
FROM (
    SELECT g.region_id, g.county, g.state,
           SUM(r.month >= '2018-01') AS months_since_2018,
           SUM(r.month >= '2023-06') AS months_since_2023,
           (SELECT COUNT(DISTINCT month) FROM rents WHERE month >= '2018-01') AS all_2018,
           (SELECT COUNT(DISTINCT month) FROM rents WHERE month >= '2023-06') AS all_2023
    FROM regions g LEFT JOIN rents r USING (region_id)
    WHERE g.level = 'zip' AND g.metro LIKE 'New York%'
    GROUP BY g.region_id
)
GROUP BY area, county
ORDER BY area, zip_codes_in_file DESC;
