"""Pull the Census Bureau 2023 cartographic boundary file for counties (1:20,000,000, KML).

Saved exactly as the server sent it under data_raw/ with the pull date in the
name; one row is appended to data_raw/manifest.csv. Row count = number of
county features (Placemarks) in the KML inside the zip.
"""
import csv
import hashlib
import io
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data_raw"
MANIFEST = RAW / "manifest.csv"
TODAY = datetime.now().strftime("%Y-%m-%d")
URL = "https://www2.census.gov/geo/tiger/GENZ2023/kml/cb_2023_us_county_20m.zip"
NAME = f"cb_2023_us_county_20m_kml_{TODAY}.zip"


def main():
    path = RAW / NAME
    if path.exists():
        print(f"{NAME}: already pulled, left unchanged")
        return
    resp = requests.get(URL, timeout=300)
    resp.raise_for_status()
    body = resp.content
    if not body.startswith(b"PK"):
        raise SystemExit(f"{URL} did not return a zip file")
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        (kml,) = [n for n in z.namelist() if n.lower().endswith(".kml")]
        rows = z.read(kml).count(b"<Placemark")
    pulled = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    path.write_bytes(body)
    with MANIFEST.open("a", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerow([NAME, URL, pulled, len(body), hashlib.sha256(body).hexdigest(), rows])
    print(f"{NAME}: {rows} county features, {len(body):,} bytes")


if __name__ == "__main__":
    main()
