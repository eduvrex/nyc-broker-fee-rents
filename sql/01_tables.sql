-- Tables for the rent study. Run first; load.py then fills regions and rents.
DROP TABLE IF EXISTS rents;
DROP TABLE IF EXISTS regions;
DROP TABLE IF EXISTS windows;

CREATE TABLE regions (
    region_id  INTEGER PRIMARY KEY,
    level      TEXT NOT NULL,      -- 'city' or 'zip'
    name       TEXT NOT NULL,      -- city name or ZIP code
    city       TEXT,               -- for ZIP codes, the city they sit in
    state      TEXT,
    metro      TEXT,
    county     TEXT,
    size_rank  INTEGER             -- Zillow's size ranking, 0 = largest
);

CREATE TABLE rents (
    region_id  INTEGER NOT NULL REFERENCES regions(region_id),
    month      TEXT    NOT NULL,   -- 'YYYY-MM'
    rent       REAL    NOT NULL,   -- Zillow index, dollars a month
    PRIMARY KEY (region_id, month)
) WITHOUT ROWID;

-- Every before/after comparison in the study is one row here.
-- trend_* is the year before the "before" window, used for the trend-adjusted check.
-- years_apart is the distance between the middle of the two windows.
CREATE TABLE windows (
    test         TEXT PRIMARY KEY,
    kind         TEXT NOT NULL,    -- 'main', 'variant' or 'fake'
    trend_start  TEXT, trend_end TEXT,
    base_start   TEXT NOT NULL, base_end TEXT NOT NULL,
    post_start   TEXT NOT NULL, post_end TEXT NOT NULL,
    years_apart  REAL NOT NULL
);

INSERT INTO windows VALUES
 ('main',           'main',    '2023-06','2024-05', '2024-06','2025-05', '2025-09','2026-08', 1.25),
 ('early_baseline', 'variant', '2022-12','2023-11', '2023-12','2024-11', '2025-09','2026-08', 1.75),
 ('later_window',   'variant', '2023-06','2024-05', '2024-06','2025-05', '2025-12','2026-11', 1.50),
 ('fake_2017_06',   'fake', NULL,NULL, '2016-06','2017-05', '2017-09','2018-08', 1.25),
 ('fake_2018_06',   'fake', NULL,NULL, '2017-06','2018-05', '2018-09','2019-08', 1.25),
 ('fake_2018_12',   'fake', NULL,NULL, '2017-12','2018-11', '2019-03','2020-02', 1.25),
 ('fake_2023_06',   'fake', NULL,NULL, '2022-06','2023-05', '2023-09','2024-08', 1.25),
 ('fake_2023_09',   'fake', NULL,NULL, '2022-09','2023-08', '2023-12','2024-11', 1.25),
 ('fake_2023_12',   'fake', NULL,NULL, '2022-12','2023-11', '2024-03','2025-02', 1.25),
 ('fake_2024_03',   'fake', NULL,NULL, '2023-03','2024-02', '2024-06','2025-05', 1.25);
