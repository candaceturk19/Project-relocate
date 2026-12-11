"""Pull ACS 2023 5-year summary files (all geographies) from www2.census.gov.

No API key is needed. Each file is saved exactly as the server sent it under
data_raw/ with the pull date in the file name, and one row per file is
appended to data_raw/manifest.csv. A response that is not a data file (for
example an HTML error page) is rejected before anything is written.
"""
import csv
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data_raw"
MANIFEST = RAW / "manifest.csv"
TODAY = datetime.now().strftime("%Y-%m-%d")

SF = "https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF"
PULLS = {
    f"acsdt5y2023-b01003_{TODAY}.dat": f"{SF}/data/5YRData/acsdt5y2023-b01003.dat",  # total population
    f"acsdt5y2023-b20004_{TODAY}.dat": f"{SF}/data/5YRData/acsdt5y2023-b20004.dat",  # median earnings by education
    f"acsdt5y2023-b25064_{TODAY}.dat": f"{SF}/data/5YRData/acsdt5y2023-b25064.dat",  # median gross rent
    f"Geos20235YR_{TODAY}.txt": f"{SF}/documentation/Geos20235YR.txt",  # geography names
}


def main():
    with MANIFEST.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        for name, url in PULLS.items():
            path = RAW / name
            if path.exists():
                raise SystemExit(f"{path} already exists; raw files are never overwritten")
            resp = requests.get(url, timeout=600)
            resp.raise_for_status()
            body = resp.content
            if body.lstrip(b"\xef\xbb\xbf").lstrip().lower().startswith(b"<"):
                raise SystemExit(f"{url} returned a web page, not a data file")
            pulled = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            path.write_bytes(body)
            rows = body.count(b"\n") - 1  # minus the header line
            if not body.endswith(b"\n"):
                rows += 1
            writer.writerow([name, url, pulled, len(body), hashlib.sha256(body).hexdigest(), rows])
            print(f"{name}: {rows} rows, {len(body):,} bytes")


if __name__ == "__main__":
    main()
