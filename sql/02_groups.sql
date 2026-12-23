-- Who is compared with whom. The rules are the ones written in PLAN.md.
DROP TABLE IF EXISTS groups;
CREATE TABLE groups (
    group_name TEXT NOT NULL,
    region_id  INTEGER NOT NULL REFERENCES regions(region_id),
    PRIMARY KEY (group_name, region_id)
) WITHOUT ROWID;

-- New York City itself.
INSERT INTO groups
SELECT 'nyc', region_id FROM regions
WHERE level = 'city' AND name = 'New York' AND state = 'NY';

-- Main group: places in the New York metro area, outside the city, with a rent
-- in every month since January 2018. The Hamptons are summer vacation markets.
INSERT INTO groups
SELECT 'nearby', g.region_id
FROM regions g
JOIN rents r ON r.region_id = g.region_id AND r.month >= '2018-01'
WHERE g.level = 'city'
  AND g.metro LIKE 'New York%'
  AND g.name NOT IN ('New York', 'East Hampton', 'Southampton')
GROUP BY g.region_id
HAVING COUNT(*) = (SELECT COUNT(DISTINCT month) FROM rents WHERE month >= '2018-01');

-- Jersey City and Hoboken banned rent-setting software in mid-2025.
INSERT INTO groups
SELECT 'nearby_without_jc_hoboken', g.region_id
FROM groups g JOIN regions r USING (region_id)
WHERE g.group_name = 'nearby' AND r.name NOT IN ('Jersey City', 'Hoboken');

-- The nearby cities closest to Manhattan.
INSERT INTO groups
SELECT 'closest_to_manhattan', g.region_id
FROM groups g JOIN regions r USING (region_id)
WHERE g.group_name = 'nearby'
  AND r.name IN ('Jersey City', 'Hoboken', 'Union City', 'West New York',
                 'North Bergen Township', 'Fort Lee', 'Bayonne');

-- The 58 largest cities apart from New York and Boston.
-- Boston is out because Massachusetts passed its own broker fee law in August 2025.
INSERT INTO groups
SELECT 'large_us', region_id FROM regions
WHERE level = 'city' AND size_rank < 60
  AND NOT (name = 'New York' AND state = 'NY')
  AND NOT (name = 'Boston'   AND state = 'MA');

-- ZIP codes with a rent in every month since June 2023, by borough or "nearby".
INSERT INTO groups
SELECT CASE g.county
           WHEN 'New York County' THEN 'zip_manhattan'
           WHEN 'Kings County'    THEN 'zip_brooklyn'
           WHEN 'Queens County'   THEN 'zip_queens'
           WHEN 'Bronx County'    THEN 'zip_bronx'
           ELSE 'zip_nearby'
       END,
       g.region_id
FROM regions g
JOIN rents r ON r.region_id = g.region_id AND r.month >= '2023-06'
WHERE g.level = 'zip'
  AND g.metro LIKE 'New York%'
  AND g.county <> 'Richmond County'              -- Staten Island: only 4 complete ZIP codes
  AND COALESCE(g.city, '') NOT IN ('East Hampton', 'Southampton')
GROUP BY g.region_id
HAVING COUNT(*) = (SELECT COUNT(DISTINCT month) FROM rents WHERE month >= '2023-06');
