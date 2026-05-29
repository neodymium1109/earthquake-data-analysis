"""
Phase 2 — Data Cleaning + Derived Columns
GUVI/HCL Capstone: Global Seismic Trends

Input:  usgs_earthquakes_raw.csv   (527,427 rows, 26 columns)
Output: usgs_earthquakes_clean.csv (527,427 rows, 33 columns)

Cleaning steps:
1. Fix data types  → convert time, updated to datetime
2. Fix missing values → fill nulls in numeric + text columns
3. Clean text fields → normalize magType, status, type
4. Regex extraction → extract country from place
5. Derived columns → year, month, day, day_of_week,
                     depth_category, mag_category
"""

import pandas as pd
import re

# ── STEP 0: Load raw data ─────────────────────────────────────────────────────
print("Loading raw data...")
df = pd.read_csv("usgs_earthquakes_raw.csv")
print(f"Loaded: {df.shape[0]:,} rows × {df.shape[1]} columns")
print("-" * 50)

# ── STEP 1: Fix data types ────────────────────────────────────────────────────
print("Step 1: Converting time columns to datetime...")

df["time"]    = pd.to_datetime(df["time"],    utc=True, errors="coerce")
df["updated"] = pd.to_datetime(df["updated"], utc=True, errors="coerce")

print(f"  time dtype    : {df['time'].dtype}")
print(f"  updated dtype : {df['updated'].dtype}")

# ── STEP 2: Fix missing numeric values ───────────────────────────────────────
print("\nStep 2: Filling missing numeric values...")

# Fill with median (best for skewed data like seismic readings)
for col in ["nst", "dmin", "gap", "rms"]:
    median_val = df[col].median()
    missing    = df[col].isnull().sum()
    df[col]    = df[col].fillna(median_val)
    print(f"  {col:<12} filled {missing:>7,} nulls with median ({median_val:.3f})")

# Fill completely empty columns with 0
for col in ["magError", "depthError", "magNst"]:
    df[col] = df[col].fillna(0)
    print(f"  {col:<12} filled all nulls with 0")

# ── STEP 3: Fix missing text values ──────────────────────────────────────────
print("\nStep 3: Filling missing text values...")

for col in ["locationSource", "magSource"]:
    missing  = df[col].isnull().sum()
    df[col]  = df[col].fillna("unknown")
    print(f"  {col:<16} filled {missing:>7,} nulls with 'unknown'")

# ── STEP 4: Normalize text columns ───────────────────────────────────────────
print("\nStep 4: Normalizing text columns...")

for col in ["magType", "status", "type", "net"]:
    df[col] = df[col].str.lower().str.strip()
    print(f"  {col} → lowercase + stripped")

# ── STEP 5: Extract country using Regex ──────────────────────────────────────
print("\nStep 5: Extracting country from place using Regex...")

def extract_country(place):
    """
    USGS place looks like:
      '15 km NE of Anchorage, Alaska'      → 'Alaska'
      '45 km SW of Hilo, Hawaii'           → 'Hawaii'
      '132 km SSE of Kodiak, Alaska'       → 'Alaska'
      'Northern California'                → 'Northern California'

    Regex: grab everything after the last comma
    If no comma, use the whole string
    """
    if pd.isnull(place):
        return "Unknown"
    # Extract text after last comma, strip spaces
    match = re.search(r',\s*([^,]+)$', str(place))
    if match:
        return match.group(1).strip()
    return str(place).strip()

df["country"] = df["place"].apply(extract_country)
print(f"  Extracted country from {len(df):,} rows")
print(f"  Top 5 countries found:")
print(df["country"].value_counts().head())

# ── STEP 6: Add derived time columns ─────────────────────────────────────────
print("\nStep 6: Adding year, month, day, day_of_week columns...")

df["year"]        = df["time"].dt.year
df["month"]       = df["time"].dt.month
df["day"]         = df["time"].dt.day
df["hour"]        = df["time"].dt.hour
df["day_of_week"] = df["time"].dt.day_name()   # Monday, Tuesday etc.

print(f"  year, month, day, hour, day_of_week added")

# ── STEP 7: Add depth_category ───────────────────────────────────────────────
print("\nStep 7: Adding depth_category...")

def depth_category(depth):
    """
    Seismology standard depth classification:
    Shallow      : 0  - 70 km   (most dangerous, close to surface)
    Intermediate : 70 - 300 km
    Deep         : 300+ km
    """
    if pd.isnull(depth):
        return "Unknown"
    if depth < 70:
        return "Shallow"
    elif depth < 300:
        return "Intermediate"
    else:
        return "Deep"

df["depth_category"] = df["depth_km"].apply(depth_category)
print(df["depth_category"].value_counts().to_string())

# ── STEP 8: Add mag_category ─────────────────────────────────────────────────
print("\nStep 8: Adding mag_category...")

def mag_category(mag):
    """
    USGS standard magnitude classification:
    Micro      : < 2.0   (not felt)
    Minor      : 2.0-3.9 (felt slightly)
    Moderate   : 4.0-4.9 (felt widely)
    Strong     : 5.0-5.9 (minor damage)
    Major      : 6.0-6.9 (serious damage)
    Great      : 7.0+    (devastating)
    """
    if pd.isnull(mag):
        return "Unknown"
    if mag < 2.0:
        return "Micro"
    elif mag < 4.0:
        return "Minor"
    elif mag < 5.0:
        return "Moderate"
    elif mag < 6.0:
        return "Strong"
    elif mag < 7.0:
        return "Major"
    else:
        return "Great"

df["mag_category"] = df["mag"].apply(mag_category)
print(df["mag_category"].value_counts().to_string())

# ── STEP 9: Final check ───────────────────────────────────────────────────────
print("\n" + "=" * 50)
print("FINAL SUMMARY")
print("=" * 50)
print(f"Rows    : {df.shape[0]:,}")
print(f"Columns : {df.shape[1]}  (was 26, now {df.shape[1]})")
print(f"\nMissing values remaining:")
remaining = df.isnull().sum()
remaining = remaining[remaining > 0]
if len(remaining) == 0:
    print("  None! All nulls handled.")
else:
    print(remaining)

# ── STEP 10: Save clean data ──────────────────────────────────────────────────
print("\nSaving clean data...")
df.to_csv("usgs_earthquakes_clean.csv", index=False)
print(f"Saved → usgs_earthquakes_clean.csv")
print(f"Columns: {list(df.columns)}")
print("\nPhase 2 complete!")