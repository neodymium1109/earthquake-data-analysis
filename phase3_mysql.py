"""
Phase 3 — Store Clean Data in MySQL
GUVI/HCL Capstone: Global Seismic Trends

Input:  usgs_earthquakes_clean.csv (527,427 rows, 34 columns)
Output: MySQL table 'earthquakes' inside 'earthquake_db'

Steps:
1. Connect to MySQL
2. Create the earthquakes table
3. Insert all 527,427 rows
4. Verify the data loaded correctly
"""

import pandas as pd
from sqlalchemy import create_engine, text

# ── STEP 1: Connect to MySQL ──────────────────────────────────────────────────
print("Step 1: Connecting to MySQL...")

DB_USER     = "root"
DB_PASSWORD = "Nirmala1109@"
DB_HOST     = "localhost"
DB_NAME     = "earthquake1_db"
from urllib.parse import quote_plus
password = quote_plus("Nirmala1109@")
connection_string = f"mysql+pymysql://{DB_USER}:{password}@{DB_HOST}/{DB_NAME}"

try:
    engine = create_engine(connection_string)
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    print("  Connected to MySQL successfully!")
except Exception as e:
    print(f"  Connection failed: {e}")
    print("  Check your password and make sure MySQL is running.")
    exit()

# ── STEP 2: Load clean CSV ────────────────────────────────────────────────────
print("\nStep 2: Loading clean CSV...")
df = pd.read_csv("usgs_earthquakes_clean.csv")
print(f"  Loaded: {df.shape[0]:,} rows x {df.shape[1]} columns")

# ── STEP 3: Fix data types before inserting ───────────────────────────────────
print("\nStep 3: Fixing data types...")

# Convert time columns back to datetime
df["time"]    = pd.to_datetime(df["time"],    utc=True, errors="coerce")
df["updated"] = pd.to_datetime(df["updated"], utc=True, errors="coerce")

# Convert time to naive datetime (MySQL doesn't store timezone)
df["time"]    = df["time"].dt.tz_localize(None)
df["updated"] = df["updated"].dt.tz_localize(None)

# Make sure numeric columns are correct type
for col in ["latitude", "longitude", "depth_km", "mag",
            "nst", "dmin", "rms", "gap",
            "magError", "depthError", "magNst"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Make sure integer columns are correct
for col in ["tsunami", "sig", "year", "month", "day", "hour"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

print("  Data types fixed!")

# ── STEP 4: Create MySQL table ────────────────────────────────────────────────
print("\nStep 4: Creating earthquakes table in MySQL...")

create_table_sql = """
CREATE TABLE IF NOT EXISTS earthquakes (
    id              VARCHAR(20)     PRIMARY KEY,
    time            DATETIME,
    updated         DATETIME,
    latitude        FLOAT,
    longitude       FLOAT,
    depth_km        FLOAT,
    mag             FLOAT,
    magType         VARCHAR(10),
    place           VARCHAR(255),
    status          VARCHAR(20),
    tsunami         TINYINT,
    sig             INT,
    net             VARCHAR(10),
    nst             FLOAT,
    dmin            FLOAT,
    rms             FLOAT,
    gap             FLOAT,
    magError        FLOAT,
    depthError      FLOAT,
    magNst          FLOAT,
    locationSource  VARCHAR(50),
    magSource       VARCHAR(50),
    types           VARCHAR(255),
    ids             VARCHAR(255),
    sources         VARCHAR(100),
    type            VARCHAR(50),
    country         VARCHAR(100),
    year            INT,
    month           INT,
    day             INT,
    hour            INT,
    day_of_week     VARCHAR(15),
    depth_category  VARCHAR(20),
    mag_category    VARCHAR(20)
);
"""

with engine.connect() as conn:
    conn.execute(text("DROP TABLE IF EXISTS earthquakes"))
    conn.execute(text(create_table_sql))
    conn.commit()
print("  Table 'earthquakes' created!")

# ── STEP 5: Insert data in batches ────────────────────────────────────────────
print("\nStep 5: Inserting 527,427 rows into MySQL...")
print("  This will take 3-5 minutes, please wait...")

BATCH_SIZE = 5000
total_rows = len(df)
inserted   = 0

for start in range(0, total_rows, BATCH_SIZE):
    batch = df.iloc[start : start + BATCH_SIZE]
    batch.to_sql(
        name       = "earthquakes",
        con        = engine,
        if_exists  = "append",
        index      = False,
        method     = "multi",
    )
    inserted += len(batch)
    pct = (inserted / total_rows) * 100
    print(f"  Inserted {inserted:>7,} / {total_rows:,} rows ({pct:.1f}%)")

# ── STEP 6: Verify data ───────────────────────────────────────────────────────
print("\nStep 6: Verifying data in MySQL...")

with engine.connect() as conn:
    # Total rows
    result = conn.execute(text("SELECT COUNT(*) FROM earthquakes"))
    count  = result.fetchone()[0]
    print(f"  Total rows in MySQL : {count:,}")

    # Sample query 1 — magnitude categories
    print("\n  Magnitude breakdown:")
    result = conn.execute(text("""
        SELECT mag_category, COUNT(*) as count
        FROM earthquakes
        GROUP BY mag_category
        ORDER BY count DESC
    """))
    for row in result:
        print(f"    {row[0]:<12} : {row[1]:>7,}")

    # Sample query 2 — depth categories
    print("\n  Depth breakdown:")
    result = conn.execute(text("""
        SELECT depth_category, COUNT(*) as count
        FROM earthquakes
        GROUP BY depth_category
        ORDER BY count DESC
    """))
    for row in result:
        print(f"    {row[0]:<14} : {row[1]:>7,}")

    # Sample query 3 — top 5 countries
    print("\n  Top 5 most active countries:")
    result = conn.execute(text("""
        SELECT country, COUNT(*) as count
        FROM earthquakes
        GROUP BY country
        ORDER BY count DESC
        LIMIT 5
    """))
    for row in result:
        print(f"    {row[0]:<20} : {row[1]:>7,}")

print("\n" + "=" * 50)
print("Phase 3 complete!")
print(f"527,427 rows stored in MySQL → earthquake_db.earthquakes")
print("=" * 50)