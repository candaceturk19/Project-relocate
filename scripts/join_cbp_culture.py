"""Join County Business Patterns 2023 arts, entertainment and recreation
establishments (NAICS 71) to the county table and compute them per 10,000 residents.

Inputs:
  data_clean/county_2023_us_safety.csv      (made by join_chr_homicide.py)
  data_raw/cbp23co_2026-12-08.zip           (never changed)
Output: data_clean/county_2023_us_factors.csv

Steps (logged in output/cleaning_log.md; no row removed; control total population):
  1. join: CBP rows with naics == "71----" (sector total) left-joined by
     5-digit FIPS text (fipstate + fipscty).
  2. arts_est from arts_est_raw: number; a county absent from CBP has no
     NAICS 71 establishments, so missing -> 0 (project decision).
  3. culture_per_10k = arts_est / population * 10,000 (ACS 2023 5-year population).
"""
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data_clean" / "county_2023_us_safety.csv"
CBP = ROOT / "data_raw" / "cbp23co_2026-12-08.zip"
OUT = ROOT / "data_clean" / "county_2023_us_factors.csv"
LOG = ROOT / "output" / "cleaning_log.md"
TEXT = {"fips": str, "state_fips": str, "GEO_ID": str}


def check(df, step, lines):
    msg = f"rows {len(df):,}; columns {df.shape[1]}; population total {df['population'].sum():,}"
    lines.append(f"- check after {step}: {msg}")
    print(lines[-1])


def main():
    lines = [f"\n## {date.today()} Join CBP 2023 NAICS 71 establishments (script scripts/join_cbp_culture.py)"]
    df = pd.read_csv(SRC, dtype=TEXT)
    check(df, "load", lines)

    with zipfile.ZipFile(CBP) as z:
        cbp = pd.read_csv(z.open("cbp23co.txt"), dtype=str, usecols=["fipstate", "fipscty", "naics", "est"])
    cbp = cbp[cbp["naics"] == "71----"].copy()
    cbp["fips"] = cbp["fipstate"] + cbp["fipscty"]
    assert cbp["fips"].str.fullmatch(r"\d{5}").all() and cbp["fips"].is_unique
    cbp = cbp[["fips", "est"]].rename(columns={"est": "arts_est_raw"})

    df = df.merge(cbp, on="fips", how="left", validate="one_to_one")
    found = int(df["arts_est_raw"].notna().sum())
    cbp_only = sorted(set(cbp["fips"]) - set(df["fips"]))
    lines.append(
        f"- join CBP NAICS 71 by fips: {found:,} of {len(df):,} counties found; {len(df) - found:,} not in CBP; "
        f"{len(cbp_only)} CBP codes not in our table ({', '.join(cbp_only) or 'none'})"
    )
    print(lines[-1])
    check(df, "step 1 join", lines)

    missing = int(df["arts_est_raw"].isna().sum())
    df["arts_est"] = pd.to_numeric(df["arts_est_raw"]).fillna(0).astype(int)
    lines.append(
        f"- arts_est_raw: converted to whole number in new column arts_est; counties absent from CBP set to 0 "
        f"(no NAICS 71 establishments), {missing:,} rows affected"
    )
    print(lines[-1])
    check(df, "step 2 arts_est", lines)

    df["culture_per_10k"] = df["arts_est"] / df["population"] * 10_000
    lines.append(
        f"- culture_per_10k: new column, arts_est / population x 10,000; "
        f"{int(df['culture_per_10k'].notna().sum()):,} rows have a value"
    )
    print(lines[-1])
    check(df, "step 3 culture_per_10k", lines)

    df.to_csv(OUT, index=False)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
