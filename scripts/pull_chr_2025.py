"""Pull the County Health Rankings 2025 analytic data and data dictionary.

Files are saved exactly as the server sent them under data_raw/ with the pull
date in the name, and one row per file is appended to data_raw/manifest.csv.
Row count: data lines below the first header line (for the .xlsx, data rows
of the first sheet below its header).
"""
import csv
import hashlib
import io
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data_raw"
MANIFEST = RAW / "manifest.csv"
TODAY = datetime.now().strftime("%Y-%m-%d")

DOCS = "https://www.countyhealthrankings.org/sites/default/files/media/document"
PULLS = {
    f"chr_analytic_data2025_v3_{TODAY}.csv": f"{DOCS}/analytic_data2025_v3.csv",
    f"chr_DataDictionary_2025_{TODAY}.xlsx": f"{DOCS}/DataDictionary_2025.xlsx",
    f"chr_2025_County_Health_Rankings_Data_v4_{TODAY}.xlsx": f"{DOCS}/2025%20County%20Health%20Rankings%20Data%20-%20v4.xlsx",
    f"chr_2025_CSV_SAS_Analytic_Documentation_{TODAY}.pdf": f"{DOCS}/2025%20CHR%20CSV%20SAS%20Analytic%20Documentation.pdf",
}


def count_rows(name, body):
    if name.endswith(".pdf"):
        return ""  # a document, not a table
    if name.startswith("chr_analytic"):
        # CHR CSVs have two header lines: labels, then variable names
        return len(pd.read_csv(io.BytesIO(body), skiprows=[0], dtype=str, encoding="latin-1"))
    if name.endswith(".xlsx"):
        return len(pd.read_excel(io.BytesIO(body)))  # first sheet only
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
            resp = requests.get(url, timeout=600, headers={"User-Agent": "Mozilla/5.0"})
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
