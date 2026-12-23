-- Step 1 of the difference-in-differences: one before/after change per place and test.
-- Changes are in log points x 100, which are close to percent for small changes.
-- A place is used only if it has all twelve months on both sides.
DROP TABLE IF EXISTS changes;
CREATE TABLE changes AS
WITH averages AS (
    SELECT w.test, r.region_id, w.years_apart,
           AVG(CASE WHEN r.month BETWEEN w.trend_start AND w.trend_end THEN 100 * LN(r.rent) END) AS trend_avg,
           AVG(CASE WHEN r.month BETWEEN w.base_start  AND w.base_end  THEN 100 * LN(r.rent) END) AS base_avg,
           AVG(CASE WHEN r.month BETWEEN w.post_start  AND w.post_end  THEN 100 * LN(r.rent) END) AS post_avg,
           SUM(r.month BETWEEN w.trend_start AND w.trend_end) AS trend_months,
           SUM(r.month BETWEEN w.base_start  AND w.base_end)  AS base_months,
           SUM(r.month BETWEEN w.post_start  AND w.post_end)  AS post_months
    FROM windows w CROSS JOIN rents r
    WHERE r.region_id IN (SELECT region_id FROM groups)
      AND r.month BETWEEN COALESCE(w.trend_start, w.base_start) AND w.post_end
    GROUP BY w.test, r.region_id
)
SELECT test, region_id,
       post_avg - base_avg AS change,
       -- the same change minus the growth the place was already on course for
       CASE WHEN trend_months = 12
            THEN (post_avg - base_avg) - years_apart * (base_avg - trend_avg) END AS change_vs_trend
FROM averages
WHERE base_months = 12 AND post_months = 12;
