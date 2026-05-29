-- ============================================================
-- Phase 4 — 30 SQL Analytical Queries
-- GUVI/HCL Capstone: Global Seismic Trends
-- Database: earthquake_db
-- Table: earthquakes
-- ============================================================

USE earthquake_db;

-- ============================================================
-- GROUP 1: MAGNITUDE & DEPTH (Queries 1-5)
-- ============================================================

-- Query 1: Top 10 strongest earthquakes
-- Shows the most powerful earthquakes in the dataset
SELECT id, place, mag, depth_km, time, country
FROM earthquakes
ORDER BY mag DESC
LIMIT 10;

-- Query 2: Top 10 deepest earthquakes
-- Shows earthquakes that occurred deepest inside the earth
SELECT id, place, depth_km, mag, time, country
FROM earthquakes
ORDER BY depth_km DESC
LIMIT 10;

-- Query 3: Shallow earthquakes with magnitude > 7.5
-- Most dangerous combination — close to surface AND very strong
SELECT id, place, mag, depth_km, time, country, tsunami
FROM earthquakes
WHERE depth_km < 50 AND mag > 7.5
ORDER BY mag DESC;

-- Query 4: Average depth per country (top 20)
-- Which countries have deeper vs shallower earthquakes
SELECT 
    country,
    ROUND(AVG(depth_km), 2)  AS avg_depth_km,
    COUNT(*)                  AS total_earthquakes
FROM earthquakes
GROUP BY country
ORDER BY total_earthquakes DESC
LIMIT 20;

-- Query 5: Average magnitude per magnitude type
-- Different measurement methods give different average magnitudes
SELECT 
    magType,
    ROUND(AVG(mag), 3)  AS avg_magnitude,
    COUNT(*)             AS total_events
FROM earthquakes
GROUP BY magType
ORDER BY avg_magnitude DESC;

-- ============================================================
-- GROUP 2: TIME ANALYSIS (Queries 6-10)
-- ============================================================

-- Query 6: Year with most earthquakes
-- Which year was most seismically active
SELECT 
    year,
    COUNT(*) AS total_earthquakes
FROM earthquakes
GROUP BY year
ORDER BY total_earthquakes DESC;

-- Query 7: Month with highest number of earthquakes
-- Is there a seasonal pattern in earthquake activity?
SELECT 
    month,
    CASE month
        WHEN 1  THEN 'January'   WHEN 2  THEN 'February'
        WHEN 3  THEN 'March'     WHEN 4  THEN 'April'
        WHEN 5  THEN 'May'       WHEN 6  THEN 'June'
        WHEN 7  THEN 'July'      WHEN 8  THEN 'August'
        WHEN 9  THEN 'September' WHEN 10 THEN 'October'
        WHEN 11 THEN 'November'  WHEN 12 THEN 'December'
    END AS month_name,
    COUNT(*) AS total_earthquakes
FROM earthquakes
GROUP BY month
ORDER BY total_earthquakes DESC;

-- Query 8: Day of week with most earthquakes
-- Do earthquakes happen more on certain days?
SELECT 
    day_of_week,
    COUNT(*) AS total_earthquakes
FROM earthquakes
GROUP BY day_of_week
ORDER BY total_earthquakes DESC;

-- Query 9: Count of earthquakes per hour of day
-- What time of day do most earthquakes occur?
SELECT 
    hour,
    COUNT(*) AS total_earthquakes
FROM earthquakes
GROUP BY hour
ORDER BY hour ASC;

-- Query 10: Most active reporting network
-- Which agency detects and reports the most earthquakes?
SELECT 
    net,
    COUNT(*) AS total_reported
FROM earthquakes
GROUP BY net
ORDER BY total_reported DESC;

-- ============================================================
-- GROUP 3: CASUALTIES & ECONOMIC LOSS (Queries 11-13)
-- ============================================================

-- Query 11: Top 5 places with highest significance score
-- sig column measures earthquake impact/importance
SELECT 
    place,
    country,
    sig,
    mag,
    depth_km,
    time
FROM earthquakes
ORDER BY sig DESC
LIMIT 5;

-- Query 12: Total significance score per country
-- Which countries experience the highest impact earthquakes?
SELECT 
    country,
    SUM(sig)             AS total_significance,
    ROUND(AVG(sig), 2)   AS avg_significance,
    COUNT(*)             AS total_earthquakes
FROM earthquakes
GROUP BY country
ORDER BY total_significance DESC
LIMIT 20;

-- Query 13: Average significance by magnitude category
-- How does magnitude category relate to impact?
SELECT 
    mag_category,
    ROUND(AVG(sig), 2)  AS avg_significance,
    MAX(sig)             AS max_significance,
    COUNT(*)             AS total_events
FROM earthquakes
GROUP BY mag_category
ORDER BY avg_significance DESC;

-- ============================================================
-- GROUP 4: EVENT TYPE & QUALITY METRICS (Queries 14-18)
-- ============================================================

-- Query 14: Count of reviewed vs automatic earthquakes
-- Reviewed = human verified, Automatic = computer detected only
SELECT 
    status,
    COUNT(*)                                    AS total,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) 
          OVER (), 2)                           AS percentage
FROM earthquakes
GROUP BY status
ORDER BY total DESC;

-- Query 15: Count by earthquake type
-- Most should be 'earthquake' but some are explosions, quarry blasts etc
SELECT 
    type,
    COUNT(*) AS total
FROM earthquakes
GROUP BY type
ORDER BY total DESC;

-- Query 16: Number of earthquakes by depth category
-- Shallow vs Intermediate vs Deep breakdown
SELECT 
    depth_category,
    COUNT(*)                    AS total,
    ROUND(AVG(mag), 3)          AS avg_magnitude,
    ROUND(AVG(depth_km), 2)     AS avg_depth_km
FROM earthquakes
GROUP BY depth_category
ORDER BY total DESC;

-- Query 17: Average RMS and gap per country (top 15)
-- Lower RMS + smaller gap = better data quality
SELECT 
    country,
    ROUND(AVG(rms), 4)  AS avg_rms,
    ROUND(AVG(gap), 2)  AS avg_gap,
    COUNT(*)             AS total_events
FROM earthquakes
GROUP BY country
ORDER BY total_events DESC
LIMIT 15;

-- Query 18: Events with high station coverage (nst > 50)
-- More stations = more reliable earthquake measurement
SELECT 
    country,
    COUNT(*) AS high_coverage_events
FROM earthquakes
WHERE nst > 50
GROUP BY country
ORDER BY high_coverage_events DESC
LIMIT 15;

-- ============================================================
-- GROUP 5: TSUNAMIS & ALERTS (Queries 19-20)
-- ============================================================

-- Query 19: Number of tsunamis triggered per year
-- Tracks tsunami-generating earthquakes over time
SELECT 
    year,
    COUNT(*) AS tsunami_events
FROM earthquakes
WHERE tsunami = 1
GROUP BY year
ORDER BY year ASC;

-- Query 20: Count earthquakes by magnitude category
-- Distribution of earthquake strength
SELECT 
    mag_category,
    COUNT(*)                    AS total,
    ROUND(AVG(mag), 3)          AS avg_mag,
    ROUND(AVG(depth_km), 2)     AS avg_depth
FROM earthquakes
GROUP BY mag_category
ORDER BY avg_mag DESC;

-- ============================================================
-- GROUP 6: SEISMIC PATTERN & TRENDS (Queries 21-24)
-- ============================================================

-- Query 21: Top 5 countries with highest average magnitude 
-- in the past 10 years
SELECT 
    country,
    ROUND(AVG(mag), 3)  AS avg_magnitude,
    COUNT(*)             AS total_earthquakes
FROM earthquakes
WHERE year >= YEAR(CURDATE()) - 10
GROUP BY country
HAVING COUNT(*) > 50
ORDER BY avg_magnitude DESC
LIMIT 5;

-- Query 22: Countries with both shallow AND deep earthquakes
-- in the same month
SELECT DISTINCT e1.country, e1.year, e1.month
FROM earthquakes e1
WHERE e1.depth_category = 'Shallow'
AND EXISTS (
    SELECT 1 FROM earthquakes e2
    WHERE e2.country        = e1.country
    AND   e2.year           = e1.year
    AND   e2.month          = e1.month
    AND   e2.depth_category = 'Deep'
)
ORDER BY e1.country, e1.year, e1.month
LIMIT 20;

-- Query 23: Year-over-year growth rate in earthquake count
-- Are earthquakes increasing or decreasing globally?
WITH yearly_counts AS (
    SELECT 
        year,
        COUNT(*) AS total
    FROM earthquakes
    GROUP BY year
),
yoy AS (
    SELECT 
        year,
        total,
        LAG(total) OVER (ORDER BY year) AS prev_year_total
    FROM yearly_counts
)
SELECT 
    year,
    total,
    prev_year_total,
    ROUND(
        (total - prev_year_total) * 100.0 / prev_year_total
    , 2) AS growth_rate_pct
FROM yoy
WHERE prev_year_total IS NOT NULL
ORDER BY year;

-- Query 24: Top 3 most seismically active regions
-- by combining frequency AND average magnitude
SELECT 
    country,
    COUNT(*)            AS frequency,
    ROUND(AVG(mag), 3)  AS avg_magnitude,
    ROUND(
        COUNT(*) * AVG(mag)
    , 2)                AS activity_score
FROM earthquakes
GROUP BY country
ORDER BY activity_score DESC
LIMIT 3;

-- ============================================================
-- GROUP 7: DEPTH, LOCATION & DISTANCE (Queries 25-30)
-- ============================================================

-- Query 25: Average depth of earthquakes within ±5° of equator
-- per country (latitude between -5 and 5)
SELECT 
    country,
    ROUND(AVG(depth_km), 2)  AS avg_depth_km,
    COUNT(*)                  AS total_events
FROM earthquakes
WHERE latitude BETWEEN -5 AND 5
GROUP BY country
ORDER BY total_events DESC
LIMIT 15;

-- Query 26: Countries with highest ratio of shallow to deep earthquakes
SELECT 
    country,
    SUM(CASE WHEN depth_category = 'Shallow' THEN 1 ELSE 0 END) 
                                                    AS shallow_count,
    SUM(CASE WHEN depth_category = 'Deep'    THEN 1 ELSE 0 END) 
                                                    AS deep_count,
    ROUND(
        SUM(CASE WHEN depth_category = 'Shallow' THEN 1 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN depth_category = 'Deep' THEN 1 ELSE 0 END), 0)
    , 2)                                            AS shallow_to_deep_ratio
FROM earthquakes
GROUP BY country
HAVING deep_count > 10
ORDER BY shallow_to_deep_ratio DESC
LIMIT 15;

-- Query 27: Average magnitude difference between earthquakes
-- with tsunami vs without tsunami
SELECT 
    CASE WHEN tsunami = 1 THEN 'With Tsunami' 
         ELSE 'Without Tsunami' END   AS tsunami_status,
    COUNT(*)                          AS total_events,
    ROUND(AVG(mag), 3)                AS avg_magnitude,
    ROUND(AVG(depth_km), 2)           AS avg_depth_km
FROM earthquakes
GROUP BY tsunami;

-- Query 28: Events with lowest data reliability
-- (highest gap and rms = worst station coverage)
SELECT 
    id,
    place,
    country,
    mag,
    ROUND(gap, 2)  AS azimuthal_gap,
    ROUND(rms, 4)  AS rms_error,
    nst            AS station_count,
    time
FROM earthquakes
WHERE gap  > 200
AND   rms  > 1.0
ORDER BY gap DESC, rms DESC
LIMIT 15;

-- Query 29: Pairs of consecutive earthquakes within 1 hour
-- that occurred close to each other (same country, same day, same hour)
SELECT 
    e1.id            AS quake1_id,
    e2.id            AS quake2_id,
    e1.country,
    e1.place         AS place1,
    e2.place         AS place2,
    e1.mag           AS mag1,
    e2.mag           AS mag2,
    e1.time          AS time1,
    e2.time          AS time2,
    ABS(e1.mag - e2.mag) AS mag_difference
FROM earthquakes e1
JOIN earthquakes e2
    ON  e1.country = e2.country
    AND e1.year    = e2.year
    AND e1.month   = e2.month
    AND e1.day     = e2.day
    AND e1.hour    = e2.hour
    AND e1.id      < e2.id
ORDER BY e1.time DESC
LIMIT 20;

-- Query 30: Regions with highest frequency of deep-focus earthquakes
-- depth > 300 km = deep focus, most common in subduction zones
SELECT 
    country,
    COUNT(*)                AS deep_focus_count,
    ROUND(AVG(mag),  3)     AS avg_magnitude,
    ROUND(AVG(depth_km), 2) AS avg_depth_km,
    MAX(depth_km)           AS max_depth_km
FROM earthquakes
WHERE depth_km > 300
GROUP BY country
ORDER BY deep_focus_count DESC
LIMIT 15;

-- ============================================================
-- END OF ALL 30 QUERIES
-- ============================================================