"""Pull Census County Business Patterns 2023 (county file) and its record layout.

Files are saved exactly as the server sent them under data_raw/ with the pull
date in the name, and one row per file is appended to data_raw/manifest.csv.
Row count: data lines below the header (for the .zip, of the CSV inside it).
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

CBP = "https://www2.census.gov/programs-surveys/cbp"
PULLS = {
    f"cbp23co_{TODAY}.zip": f"{CBP}/datasets/2023/cbp23co.zip",
    f"cbp_county-layout-2020_{TODAY}.txt": f"{CBP}/technical-documentation/records-layouts/2020_record_layouts/county-layout-2020.txt",
}


def count_rows(name, body):
    if name.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            (inner,) = [n for n in z.namelist() if n.lower().endswith((".txt", ".csv"))]
            body = z.read(inner)
    n = body.count(b"\n") - 1
    return n + (0 if body.endswith(b"\n") else 1)


def main():
    with MANIFEST.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        for name, url in PULLS.items():
            path = RAW / name
            if path.exists():
                print(f"{name}: already pulled, left unchanged")
                continue
            resp = requests.get(url, timeout=600)
            resp.raise_for_status()
            body = resp.content
            if body.lstrip(b"\xef\xbb\xbf").lstrip().lower().startswith(b"<"):
                raise SystemExit(f"{url} returned a web page, not a data file")
            pulled = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            path.write_bytes(body)
            rows = count_rows(name, body)
            writer.writerow([name, url, pulled, len(body), hashlib.sha256(body).hexdigest(), rows])
            print(f"{name}: {rows} rows, {len(body):,} bytes")


if __name__ == "__main__":
    main()
