-- ============================================================
-- schema.sql  –  Global Seismic Trends project
-- MySQL 8.0+
-- ============================================================

CREATE DATABASE IF NOT EXISTS earthquake_db
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE earthquake_db;

DROP TABLE IF EXISTS earthquakes;

CREATE TABLE earthquakes (
    -- ── Primary identifier ───────────────────────────────────
    id               VARCHAR(20)  NOT NULL,

    -- ── Temporal ─────────────────────────────────────────────
    time             DATETIME     NOT NULL,
    updated          DATETIME,
    year             SMALLINT,
    month            TINYINT,
    day              TINYINT,
    hour             TINYINT,
    day_of_week      VARCHAR(10),
    month_name       VARCHAR(10),

    -- ── Spatial ──────────────────────────────────────────────
    latitude         DOUBLE,
    longitude        DOUBLE,
    depth_km         DOUBLE,

    -- ── Magnitude ────────────────────────────────────────────
    mag              FLOAT,
    magType          VARCHAR(10),
    magError         FLOAT,
    magNst           FLOAT,
    magSource        VARCHAR(10),

    -- ── Location metadata ────────────────────────────────────
    place            VARCHAR(255),
    country          VARCHAR(100),
    continent        VARCHAR(50),
    locationSource   VARCHAR(10),

    -- ── Event characteristics ────────────────────────────────
    status           VARCHAR(20),
    tsunami          TINYINT      DEFAULT 0,
    alert            VARCHAR(10),
    sig              INT,
    type             VARCHAR(20),

    -- ── Network / quality ────────────────────────────────────
    net              VARCHAR(10),
    nst              FLOAT,
    dmin             FLOAT,
    rms              FLOAT,
    gap              FLOAT,
    depthError       FLOAT,
    sources          VARCHAR(255),
    types            VARCHAR(255),
    ids              VARCHAR(255),

    -- ── Derived columns ──────────────────────────────────────
    depth_category   VARCHAR(20),   -- Shallow / Intermediate / Deep
    mag_category     VARCHAR(20),   -- Minor / Light / Moderate / Strong / Major / Great
    is_shallow_major TINYINT DEFAULT 0,
    is_destructive   TINYINT DEFAULT 0,

    PRIMARY KEY (id),
    INDEX idx_time       (time),
    INDEX idx_mag        (mag),
    INDEX idx_depth      (depth_km),
    INDEX idx_country    (country),
    INDEX idx_continent  (continent),
    INDEX idx_year_month (year, month),
    INDEX idx_tsunami    (tsunami),
    INDEX idx_status     (status),
    INDEX idx_net        (net)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
