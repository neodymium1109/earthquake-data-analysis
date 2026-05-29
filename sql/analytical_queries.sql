-- ================================================================
-- analytical_queries.sql  –  Global Seismic Trends
-- All 30 analyst tasks from the project requirements
-- MySQL 8.0+  |  Database: earthquake_db
-- ================================================================

USE earthquake_db;

-- ================================================================
-- SECTION A: MAGNITUDE & DEPTH
-- ================================================================

-- Q1. Top 10 strongest earthquakes (by magnitude)
SELECT id, place, country, time, mag, depth_km, magType
FROM   earthquakes
ORDER  BY mag DESC
LIMIT  10;

-- ---------------------------------------------------------------
-- Q2. Top 10 deepest earthquakes
SELECT id, place, country, time, depth_km, mag
FROM   earthquakes
ORDER  BY depth_km DESC
LIMIT  10;

-- ---------------------------------------------------------------
-- Q3. Shallow earthquakes (depth < 50 km) with magnitude > 7.5
SELECT id, place, country, time, mag, depth_km, tsunami, alert
FROM   earthquakes
WHERE  depth_km < 50
  AND  mag > 7.5
ORDER  BY mag DESC;

-- ---------------------------------------------------------------
-- Q4. Average earthquake depth per continent
SELECT   continent,
         ROUND(AVG(depth_km), 2)  AS avg_depth_km,
         COUNT(*)                 AS total_events
FROM     earthquakes
WHERE    continent IS NOT NULL AND continent <> 'Unknown'
GROUP BY continent
ORDER BY avg_depth_km DESC;

-- ---------------------------------------------------------------
-- Q5. Average magnitude per magnitude type
SELECT   magType,
         ROUND(AVG(mag), 3) AS avg_mag,
         COUNT(*)            AS event_count
FROM     earthquakes
WHERE    magType IS NOT NULL
GROUP BY magType
ORDER BY avg_mag DESC;


-- ================================================================
-- SECTION B: TIME ANALYSIS
-- ================================================================

-- Q6. Year with most earthquakes
SELECT   year,
         COUNT(*) AS total_earthquakes
FROM     earthquakes
GROUP BY year
ORDER BY total_earthquakes DESC
LIMIT    1;

-- ---------------------------------------------------------------
-- Q7. Month with the highest number of earthquakes (across all years)
SELECT   month,
         month_name,
         COUNT(*) AS total_earthquakes
FROM     earthquakes
GROUP BY month, month_name
ORDER BY total_earthquakes DESC
LIMIT    1;

-- ---------------------------------------------------------------
-- Q8. Day of week with most earthquakes
SELECT   day_of_week,
         COUNT(*) AS total_earthquakes
FROM     earthquakes
GROUP BY day_of_week
ORDER BY total_earthquakes DESC
LIMIT    1;

-- ---------------------------------------------------------------
-- Q9. Count of earthquakes per hour of day
SELECT   hour,
         COUNT(*) AS total_earthquakes
FROM     earthquakes
GROUP BY hour
ORDER BY hour;

-- ---------------------------------------------------------------
-- Q10. Most active reporting network
SELECT   net,
         COUNT(*) AS reports
FROM     earthquakes
WHERE    net IS NOT NULL
GROUP BY net
ORDER BY reports DESC
LIMIT    10;


-- ================================================================
-- SECTION C: CASUALTIES & ECONOMIC LOSS
-- ================================================================
-- Note: The USGS API does not provide direct casualty/economic-loss fields.
-- In a real implementation these would be joined from a supplementary
-- disaster-loss dataset (e.g. EM-DAT, SHELDUS).  The queries below use
-- the 'sig' (significance) score and mag as proxies for impact.

-- Q11. Top 5 places with highest estimated impact (sig as proxy for casualties)
SELECT   place, country, time, mag, depth_km, sig AS impact_score
FROM     earthquakes
ORDER BY sig DESC
LIMIT    5;

-- ---------------------------------------------------------------
-- Q12. Total estimated economic impact per continent
--      (using SUM of sig as a relative impact indicator)
SELECT   continent,
         SUM(sig)              AS total_impact_score,
         ROUND(AVG(sig), 1)   AS avg_impact_score,
         COUNT(*)              AS event_count
FROM     earthquakes
WHERE    continent IS NOT NULL AND continent <> 'Unknown'
GROUP BY continent
ORDER BY total_impact_score DESC;

-- ---------------------------------------------------------------
-- Q13. Average impact score by alert level
SELECT   COALESCE(alert, 'none') AS alert_level,
         ROUND(AVG(sig), 1)      AS avg_impact_score,
         COUNT(*)                 AS event_count
FROM     earthquakes
GROUP BY alert
ORDER BY avg_impact_score DESC;


-- ================================================================
-- SECTION D: EVENT TYPE & QUALITY METRICS
-- ================================================================

-- Q14. Count of reviewed vs automatic earthquakes
SELECT   status,
         COUNT(*) AS total,
         ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM     earthquakes
WHERE    status IS NOT NULL
GROUP BY status;

-- ---------------------------------------------------------------
-- Q15. Count by earthquake type (type column)
SELECT   type,
         COUNT(*) AS total
FROM     earthquakes
WHERE    type IS NOT NULL
GROUP BY type
ORDER BY total DESC;

-- ---------------------------------------------------------------
-- Q16. Number of earthquakes by data type (from 'types' column)
--      Unnests comma-separated types list
SELECT   TRIM(BOTH ',' FROM t.data_type) AS data_type,
         COUNT(*)                          AS event_count
FROM     earthquakes e
JOIN     JSON_TABLE(
           CONCAT('["', REPLACE(TRIM(',' FROM e.types), ',', '","'), '"]'),
           '$[*]' COLUMNS (data_type VARCHAR(50) PATH '$')
         ) t
WHERE    TRIM(BOTH ',' FROM t.data_type) <> ''
GROUP BY data_type
ORDER BY event_count DESC;

-- ---------------------------------------------------------------
-- Q17. Average RMS and gap per continent
SELECT   continent,
         ROUND(AVG(rms), 4) AS avg_rms,
         ROUND(AVG(gap), 2) AS avg_gap_deg
FROM     earthquakes
WHERE    continent IS NOT NULL AND continent <> 'Unknown'
GROUP BY continent
ORDER BY avg_gap_deg;

-- ---------------------------------------------------------------
-- Q18. Events with high station coverage (nst > 50)
SELECT   id, place, country, time, mag, nst, gap
FROM     earthquakes
WHERE    nst > 50
ORDER BY nst DESC
LIMIT    20;


-- ================================================================
-- SECTION E: TSUNAMIS & ALERTS
-- ================================================================

-- Q19. Number of tsunamis triggered per year
SELECT   year,
         SUM(tsunami)  AS tsunami_events,
         COUNT(*)      AS total_events,
         ROUND(100.0 * SUM(tsunami) / COUNT(*), 3) AS tsunami_pct
FROM     earthquakes
GROUP BY year
ORDER BY year;

-- ---------------------------------------------------------------
-- Q20. Count earthquakes by alert level
SELECT   COALESCE(alert, 'none') AS alert_level,
         COUNT(*) AS event_count
FROM     earthquakes
GROUP BY alert
ORDER BY event_count DESC;


-- ================================================================
-- SECTION F: SEISMIC PATTERN & TRENDS ANALYSIS
-- ================================================================

-- Q21. Top 5 countries with highest average magnitude (last 10 years)
SELECT   country,
         ROUND(AVG(mag), 3) AS avg_magnitude,
         COUNT(*)            AS event_count
FROM     earthquakes
WHERE    year >= YEAR(CURDATE()) - 10
  AND    country IS NOT NULL
GROUP BY country
HAVING   event_count >= 10        -- require statistical significance
ORDER BY avg_magnitude DESC
LIMIT    5;

-- ---------------------------------------------------------------
-- Q22. Countries that experienced both shallow AND deep earthquakes
--      within the same calendar month
SELECT DISTINCT a.country, a.year, a.month
FROM   earthquakes a
JOIN   earthquakes b
       ON  a.country = b.country
       AND a.year    = b.year
       AND a.month   = b.month
       AND a.depth_category = 'Shallow'
       AND b.depth_category = 'Deep'
WHERE  a.country IS NOT NULL
ORDER  BY a.country, a.year, a.month
LIMIT  50;

-- ---------------------------------------------------------------
-- Q23. Year-over-year growth rate in earthquake count
WITH yearly AS (
    SELECT year, COUNT(*) AS total
    FROM   earthquakes
    GROUP BY year
),
yoy AS (
    SELECT year,
           total,
           LAG(total) OVER (ORDER BY year) AS prev_year_total
    FROM   yearly
)
SELECT year,
       total,
       prev_year_total,
       ROUND(100.0 * (total - prev_year_total) / NULLIF(prev_year_total, 0), 2) AS yoy_growth_pct
FROM   yoy
ORDER  BY year;

-- ---------------------------------------------------------------
-- Q24. 3 most seismically active regions (frequency × avg magnitude composite)
SELECT   country,
         COUNT(*)            AS frequency,
         ROUND(AVG(mag), 3)  AS avg_mag,
         ROUND(COUNT(*) * AVG(mag), 1) AS activity_score
FROM     earthquakes
WHERE    country IS NOT NULL
GROUP BY country
ORDER BY activity_score DESC
LIMIT    3;


-- ================================================================
-- SECTION G: DEPTH, LOCATION & DISTANCE-BASED ANALYSIS
-- ================================================================

-- Q25. Average depth per country for quakes within ±5° latitude of equator
SELECT   country,
         ROUND(AVG(depth_km), 2) AS avg_depth_km,
         COUNT(*)                 AS event_count
FROM     earthquakes
WHERE    latitude BETWEEN -5 AND 5
  AND    country IS NOT NULL
GROUP BY country
ORDER BY avg_depth_km DESC;

-- ---------------------------------------------------------------
-- Q26. Countries with highest ratio of shallow to deep earthquakes
SELECT   country,
         SUM(CASE WHEN depth_category = 'Shallow' THEN 1 ELSE 0 END)       AS shallow_count,
         SUM(CASE WHEN depth_category = 'Deep'    THEN 1 ELSE 0 END)        AS deep_count,
         ROUND(
           SUM(CASE WHEN depth_category = 'Shallow' THEN 1 ELSE 0 END) /
           NULLIF(SUM(CASE WHEN depth_category = 'Deep' THEN 1 ELSE 0 END), 0)
         , 2) AS shallow_to_deep_ratio
FROM     earthquakes
WHERE    country IS NOT NULL
GROUP BY country
HAVING   deep_count > 0
ORDER BY shallow_to_deep_ratio DESC
LIMIT    15;

-- ---------------------------------------------------------------
-- Q27. Average magnitude difference: tsunami vs non-tsunami events
SELECT   CASE WHEN tsunami = 1 THEN 'Tsunami'
              ELSE 'No Tsunami' END AS tsunami_flag,
         ROUND(AVG(mag), 3)  AS avg_magnitude,
         ROUND(AVG(depth_km), 2) AS avg_depth_km,
         COUNT(*)             AS event_count
FROM     earthquakes
GROUP BY tsunami;

-- ---------------------------------------------------------------
-- Q28. Events with lowest data reliability (high gap + high rms)
SELECT   id, place, time, mag,
         gap, rms,
         ROUND((gap * 0.5) + (rms * 100), 2) AS unreliability_score
FROM     earthquakes
WHERE    gap  IS NOT NULL
  AND    rms  IS NOT NULL
ORDER BY unreliability_score DESC
LIMIT    20;

-- ---------------------------------------------------------------
-- Q29. Pairs of consecutive earthquakes within 50 km and 1 hour
--      Uses Haversine approximation: 1° ≈ 111 km
WITH ordered AS (
    SELECT id, time, latitude, longitude, place, mag,
           LAG(time)      OVER (ORDER BY time) AS prev_time,
           LAG(latitude)  OVER (ORDER BY time) AS prev_lat,
           LAG(longitude) OVER (ORDER BY time) AS prev_lon,
           LAG(place)     OVER (ORDER BY time) AS prev_place,
           LAG(mag)       OVER (ORDER BY time) AS prev_mag
    FROM   earthquakes
)
SELECT   id, place, mag, time,
         prev_place, prev_mag, prev_time,
         ROUND(
           111.045 * DEGREES(
             ACOS(LEAST(1.0,
               COS(RADIANS(latitude))  * COS(RADIANS(prev_lat))  *
               COS(RADIANS(longitude - prev_lon)) +
               SIN(RADIANS(latitude))  * SIN(RADIANS(prev_lat))
             ))
           ), 2
         ) AS dist_km,
         ROUND(TIMESTAMPDIFF(MINUTE, prev_time, time), 0) AS gap_minutes
FROM     ordered
WHERE    prev_time IS NOT NULL
  AND    TIMESTAMPDIFF(MINUTE, prev_time, time) <= 60
  AND    111.045 * DEGREES(
           ACOS(LEAST(1.0,
             COS(RADIANS(latitude))  * COS(RADIANS(prev_lat))  *
             COS(RADIANS(longitude - prev_lon)) +
             SIN(RADIANS(latitude))  * SIN(RADIANS(prev_lat))
           ))
         ) <= 50
ORDER BY time
LIMIT    50;

-- ---------------------------------------------------------------
-- Q30. Regions with highest frequency of deep-focus earthquakes (depth > 300 km)
SELECT   country,
         continent,
         COUNT(*)            AS deep_focus_count,
         ROUND(AVG(mag), 3)  AS avg_mag,
         ROUND(AVG(depth_km), 1) AS avg_depth_km
FROM     earthquakes
WHERE    depth_km > 300
  AND    country IS NOT NULL
GROUP BY country, continent
ORDER BY deep_focus_count DESC
LIMIT    15;
