-- Renewable Solar Energy Project
-- SQL implementation for SQLite 3
-- Dataset: renewable_clean.csv (196,776 rows) and renewable_daily.csv (2,049 rows)
-- Run this script in DB Browser for SQLite or the sqlite3 command-line tool.

PRAGMA foreign_keys = ON;

-- =========================================================
-- 1. DATABASE TABLES
-- =========================================================

CREATE TABLE IF NOT EXISTS renewable_energy (
    time TEXT NOT NULL,                 -- timestamp: YYYY-MM-DD HH:MM:SS
    energy_wh REAL,
    ghi REAL,
    temp REAL,
    pressure REAL,
    humidity REAL,
    wind_speed REAL,
    rain_1h REAL,
    snow_1h REAL,
    clouds_all REAL,
    is_sun INTEGER,
    sunlight_time REAL,
    day_length REAL,
    sunlight_ratio REAL,
    weather_type INTEGER,
    hour INTEGER,
    month INTEGER,
    year INTEGER,
    date TEXT,                          -- YYYY-MM-DD
    season TEXT,
    energy_kwh REAL
);

CREATE TABLE IF NOT EXISTS renewable_daily (
    date TEXT NOT NULL PRIMARY KEY,
    records INTEGER,
    total_kwh REAL,
    avg_ghi REAL,
    avg_temp REAL,
    avg_humidity REAL,
    avg_wind REAL,
    avg_clouds REAL,
    year INTEGER,
    month INTEGER,
    season TEXT,
    day_name TEXT,
    rolling_7d REAL
);

-- Indexes help date/time and common filter queries.
CREATE INDEX IF NOT EXISTS idx_energy_time ON renewable_energy(time);
CREATE INDEX IF NOT EXISTS idx_energy_date ON renewable_energy(date);
CREATE INDEX IF NOT EXISTS idx_energy_year_month ON renewable_energy(year, month);
CREATE INDEX IF NOT EXISTS idx_energy_season ON renewable_energy(season);
CREATE INDEX IF NOT EXISTS idx_energy_weather ON renewable_energy(weather_type);

-- =========================================================
-- 2. DATA QUALITY CHECKS
-- Run these after importing the CSV files.
-- =========================================================

-- Total number of records
SELECT COUNT(*) AS total_records
FROM renewable_energy;

-- Check missing values in important columns
SELECT
    SUM(CASE WHEN time IS NULL OR TRIM(time) = '' THEN 1 ELSE 0 END) AS missing_time,
    SUM(CASE WHEN energy_wh IS NULL THEN 1 ELSE 0 END) AS missing_energy,
    SUM(CASE WHEN ghi IS NULL THEN 1 ELSE 0 END) AS missing_ghi,
    SUM(CASE WHEN temp IS NULL THEN 1 ELSE 0 END) AS missing_temperature,
    SUM(CASE WHEN humidity IS NULL THEN 1 ELSE 0 END) AS missing_humidity
FROM renewable_energy;

-- Check duplicated timestamps
SELECT time, COUNT(*) AS occurrences
FROM renewable_energy
GROUP BY time
HAVING COUNT(*) > 1
ORDER BY occurrences DESC;

-- Check invalid negative values (temperature is excluded because
-- negative temperatures can be valid).
SELECT
    SUM(CASE WHEN energy_wh < 0 THEN 1 ELSE 0 END) AS negative_energy,
    SUM(CASE WHEN ghi < 0 THEN 1 ELSE 0 END) AS negative_ghi,
    SUM(CASE WHEN humidity < 0 OR humidity > 100 THEN 1 ELSE 0 END) AS invalid_humidity,
    SUM(CASE WHEN clouds_all < 0 OR clouds_all > 100 THEN 1 ELSE 0 END) AS invalid_cloud_cover
FROM renewable_energy;

-- Check the date range
SELECT MIN(time) AS first_record, MAX(time) AS last_record
FROM renewable_energy;

-- =========================================================
-- 3. EXPLORATORY DATA ANALYSIS (SQL)
-- =========================================================

-- Q1. Overall energy production
SELECT
    COUNT(*) AS total_records,
    ROUND(SUM(energy_kwh), 3) AS total_energy_kwh,
    ROUND(AVG(energy_wh), 3) AS average_energy_wh,
    ROUND(MAX(energy_wh), 3) AS maximum_energy_wh,
    ROUND(MIN(energy_wh), 3) AS minimum_energy_wh
FROM renewable_energy;

-- Q2. Average energy production by hour
SELECT
    hour,
    ROUND(AVG(energy_wh), 3) AS avg_energy_wh
FROM renewable_energy
GROUP BY hour
ORDER BY hour;

-- Q3. Average daily energy production by month
SELECT
    month,
    ROUND(AVG(total_kwh), 3) AS avg_daily_energy_kwh,
    ROUND(SUM(total_kwh), 3) AS total_month_energy_kwh
FROM renewable_daily
GROUP BY month
ORDER BY month;

-- Q4. Energy production by season
SELECT
    season,
    COUNT(*) AS number_of_days,
    ROUND(AVG(total_kwh), 3) AS avg_daily_energy_kwh,
    ROUND(SUM(total_kwh), 3) AS total_energy_kwh
FROM renewable_daily
GROUP BY season
ORDER BY CASE season
    WHEN 'Winter' THEN 1
    WHEN 'Spring' THEN 2
    WHEN 'Summer' THEN 3
    WHEN 'Autumn' THEN 4
    ELSE 5
END;

-- Q5. Top 10 days with the highest energy production
SELECT
    date,
    season,
    ROUND(total_kwh, 3) AS total_energy_kwh,
    ROUND(avg_ghi, 2) AS avg_ghi,
    ROUND(avg_temp, 2) AS avg_temperature
FROM renewable_daily
ORDER BY total_kwh DESC
LIMIT 10;

-- Q6. Bottom 10 days with the lowest energy production
SELECT
    date,
    season,
    ROUND(total_kwh, 3) AS total_energy_kwh,
    ROUND(avg_ghi, 2) AS avg_ghi,
    ROUND(avg_clouds, 2) AS avg_cloud_cover
FROM renewable_daily
ORDER BY total_kwh ASC
LIMIT 10;

-- Q7. Compare energy production on sunny and non-sunny records
SELECT
    CASE WHEN is_sun = 1 THEN 'Sunny' ELSE 'No Sun' END AS sunlight_condition,
    COUNT(*) AS records,
    ROUND(AVG(energy_wh), 3) AS avg_energy_wh,
    ROUND(SUM(energy_kwh), 3) AS total_energy_kwh
FROM renewable_energy
GROUP BY is_sun
ORDER BY is_sun DESC;

-- Q8. Energy production by cloud-cover category (daytime records)
SELECT
    CASE
        WHEN clouds_all <= 20 THEN '0-20%'
        WHEN clouds_all <= 40 THEN '21-40%'
        WHEN clouds_all <= 60 THEN '41-60%'
        WHEN clouds_all <= 80 THEN '61-80%'
        ELSE '81-100%'
    END AS cloud_cover_category,
    COUNT(*) AS records,
    ROUND(AVG(energy_wh), 3) AS avg_energy_wh
FROM renewable_energy
WHERE is_sun = 1
GROUP BY cloud_cover_category
ORDER BY MIN(clouds_all);

-- Q9. Compare energy production with and without rain (daytime only)
SELECT
    CASE WHEN rain_1h > 0 THEN 'Rain' ELSE 'No Rain' END AS rain_condition,
    COUNT(*) AS records,
    ROUND(AVG(energy_wh), 3) AS avg_energy_wh
FROM renewable_energy
WHERE is_sun = 1
GROUP BY rain_condition;

-- Q10. Compare energy production with and without snow (daytime only)
SELECT
    CASE WHEN snow_1h > 0 THEN 'Snow' ELSE 'No Snow' END AS snow_condition,
    COUNT(*) AS records,
    ROUND(AVG(energy_wh), 3) AS avg_energy_wh
FROM renewable_energy
WHERE is_sun = 1
GROUP BY snow_condition;

-- Q11. Average energy by weather type (daytime only)
SELECT
    weather_type,
    COUNT(*) AS records,
    ROUND(AVG(energy_wh), 3) AS avg_energy_wh,
    ROUND(SUM(energy_kwh), 3) AS total_energy_kwh
FROM renewable_energy
WHERE is_sun = 1
GROUP BY weather_type
ORDER BY avg_energy_wh DESC;

-- Q12. Monthly average environmental conditions and energy
SELECT
    year,
    month,
    ROUND(AVG(energy_kwh), 5) AS avg_energy_kwh_per_record,
    ROUND(AVG(ghi), 2) AS avg_ghi,
    ROUND(AVG(temp), 2) AS avg_temperature,
    ROUND(AVG(humidity), 2) AS avg_humidity,
    ROUND(AVG(clouds_all), 2) AS avg_cloud_cover
FROM renewable_energy
GROUP BY year, month
ORDER BY year, month;

-- Q13. Daily energy and 7-day rolling average
-- The rolling_7d column is already included in renewable_daily.csv.
SELECT
    date,
    ROUND(total_kwh, 3) AS daily_energy_kwh,
    ROUND(rolling_7d, 3) AS rolling_7_day_avg_kwh
FROM renewable_daily
ORDER BY date;

-- Q14. Highest-producing hour for each month
WITH hourly_monthly AS (
    SELECT
        month,
        hour,
        AVG(energy_wh) AS avg_energy_wh
    FROM renewable_energy
    GROUP BY month, hour
),
ranked_hours AS (
    SELECT
        month,
        hour,
        avg_energy_wh,
        ROW_NUMBER() OVER (
            PARTITION BY month
            ORDER BY avg_energy_wh DESC
        ) AS rn
    FROM hourly_monthly
)
SELECT
    month,
    hour AS highest_production_hour,
    ROUND(avg_energy_wh, 3) AS avg_energy_wh
FROM ranked_hours
WHERE rn = 1
ORDER BY month;

-- Q15. Daily energy compared with daily average GHI
SELECT
    date,
    ROUND(total_kwh, 3) AS total_energy_kwh,
    ROUND(avg_ghi, 2) AS avg_ghi,
    ROUND(avg_clouds, 2) AS avg_cloud_cover
FROM renewable_daily
ORDER BY total_kwh DESC
LIMIT 20;

-- =========================================================
-- 4. REUSABLE VIEWS FOR REPORTS / DASHBOARDS
-- =========================================================

CREATE VIEW IF NOT EXISTS vw_monthly_energy AS
SELECT
    year,
    month,
    ROUND(SUM(energy_kwh), 3) AS total_energy_kwh,
    ROUND(AVG(energy_wh), 3) AS avg_energy_wh,
    COUNT(*) AS records
FROM renewable_energy
GROUP BY year, month;

CREATE VIEW IF NOT EXISTS vw_seasonal_energy AS
SELECT
    season,
    ROUND(SUM(total_kwh), 3) AS total_energy_kwh,
    ROUND(AVG(total_kwh), 3) AS avg_daily_energy_kwh,
    COUNT(*) AS number_of_days
FROM renewable_daily
GROUP BY season;

CREATE VIEW IF NOT EXISTS vw_daily_energy AS
SELECT
    date,
    season,
    total_kwh,
    rolling_7d,
    avg_ghi,
    avg_temp,
    avg_humidity,
    avg_clouds
FROM renewable_daily;

CREATE VIEW IF NOT EXISTS vw_hourly_energy AS
SELECT
    hour,
    ROUND(AVG(energy_wh), 3) AS avg_energy_wh,
    COUNT(*) AS records
FROM renewable_energy
GROUP BY hour;

-- Example: use a view
SELECT * FROM vw_monthly_energy ORDER BY year, month;
SELECT * FROM vw_seasonal_energy;
SELECT * FROM vw_hourly_energy ORDER BY hour;

-- End of SQL project.
