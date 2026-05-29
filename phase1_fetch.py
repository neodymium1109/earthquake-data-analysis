"""
Phase 1 — USGS Earthquake Data Fetch
GUVI/HCL Capstone: Global Seismic Trends

Fetches 5 years of earthquake data month-by-month from the USGS query API.
Extracts all 26 features required by the project brief.
Saves raw data to usgs_earthquakes_raw.csv
"""

import requests
import csv
import time
from datetime import datetime, timezone, date
from dateutil.relativedelta import relativedelta

BASE_URL    = "https://earthquake.usgs.gov/fdsnws/event/1/query"
MIN_MAG     = 1.0
OUTPUT_FILE = "usgs_earthquakes_raw.csv"
YEARS_BACK  = 5

COLUMNS = [
    "id", "time", "updated", "latitude", "longitude", "depth_km",
    "mag", "magType", "place", "status", "tsunami", "sig", "net",
    "nst", "dmin", "rms", "gap", "magError", "depthError", "magNst",
    "locationSource", "magSource", "types", "ids", "sources", "type"
]

def ms_to_utc(ms):
    if ms is None:
        return None
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

def extract_features(feature):
    p   = feature["properties"]
    geo = feature["geometry"]["coordinates"]
    lon, lat, depth = geo[0], geo[1], geo[2]
    return {
        "id":             feature["id"],
        "time":           ms_to_utc(p.get("time")),
        "updated":        ms_to_utc(p.get("updated")),
        "latitude":       lat,
        "longitude":      lon,
        "depth_km":       depth,
        "mag":            p.get("mag"),
        "magType":        p.get("magType"),
        "place":          p.get("place"),
        "status":         p.get("status"),
        "tsunami":        p.get("tsunami"),
        "sig":            p.get("sig"),
        "net":            p.get("net"),
        "nst":            p.get("nst"),
        "dmin":           p.get("dmin"),
        "rms":            p.get("rms"),
        "gap":            p.get("gap"),
        "magError":       p.get("magError"),
        "depthError":     p.get("depthError"),
        "magNst":         p.get("magNst"),
        "locationSource": p.get("locationSource"),
        "magSource":      p.get("magSource"),
        "types":          p.get("types"),
        "ids":            p.get("ids"),
        "sources":        p.get("sources"),
        "type":           p.get("type"),
    }

def build_month_ranges(years_back):
    ranges = []
    today     = date.today()
    end_month = today.replace(day=1)
    start     = end_month - relativedelta(years=years_back)
    current   = start
    while current < end_month:
        next_month = current + relativedelta(months=1)
        ranges.append((current.strftime("%Y-%m-%d"), next_month.strftime("%Y-%m-%d")))
        current = next_month
    return ranges

def fetch_all():
    month_ranges = build_month_ranges(YEARS_BACK)
    all_records  = []
    total_months = len(month_ranges)
    print(f"Fetching {total_months} months of data ({YEARS_BACK} years)...")
    print("-" * 50)
    for i, (start, end) in enumerate(month_ranges, 1):
        params = {
            "format": "geojson", "starttime": start,
            "endtime": end, "minmagnitude": MIN_MAG, "limit": 20000,
        }
        try:
            response = requests.get(BASE_URL, params=params, timeout=30)
            if response.status_code != 200:
                print(f"  [{i}/{total_months}] {start} — ERROR {response.status_code}")
                continue
            data     = response.json()
            features = data.get("features", [])
            records  = [extract_features(f) for f in features]
            all_records.extend(records)
            print(f"  [{i}/{total_months}] {start}  ->  {len(records):>5} events  (total: {len(all_records):>7})")
        except requests.exceptions.Timeout:
            print(f"  [{i}/{total_months}] {start} — TIMEOUT, skipping")
        except requests.exceptions.ConnectionError:
            print(f"  [{i}/{total_months}] {start} — CONNECTION ERROR, skipping")
        except Exception as e:
            print(f"  [{i}/{total_months}] {start} — ERROR: {e}")
        time.sleep(0.5)
    return all_records

def save_csv(records, filepath):
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(records)
    print(f"\nSaved {len(records)} rows -> {filepath}")

if __name__ == "__main__":
    records = fetch_all()
    if records:
        save_csv(records, OUTPUT_FILE)
        print("\nPhase 1 complete!")
    else:
        print("\nNo records fetched. Check your internet connection.")
