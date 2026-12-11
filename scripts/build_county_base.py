"""Build the base county table from the raw ACS 2023 5-year summary files.

Inputs (data_raw/, never changed):
  Geos20235YR_<date>.txt         county names and codes
  acsdt5y2023-b01003_<date>.dat  total population
  acsdt5y2023-b25064_<date>.dat  median gross rent (same figure as DP04_0134E)
  acsdt5y2023-b20004_<date>.dat  median earnings, bachelor's degree, age 25+ (E005)
Output: data_clean/county_base_2023.csv

Steps (each logged in output/cleaning_log.md):
  0. build: county-level rows of the geography file (summary level 050),
     left-joined to the three tables by GEO_ID; FIPS kept as 5-digit text.
  1. rent_usd from rent_raw: ACS annotation codes (negative values) -> missing.
  2. earn_bach_usd from earn_bach_raw: same rule.
No row is removed. Control total: population.
"""
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data_raw"
PULL = "2026-12-08"
OUT = ROOT / "data_clean" / "county_base_2023.csv"
LOG = ROOT / "output" / "cleaning_log.md"

# ACS summary-file annotation codes: these stand for "not available", not numbers.
ACS_CODES = {
    -666666666: "estimate could not be computed (too few sample cases)",
    -999999999: "too few sample observations for a margin of error",
    -888888888: "not applicable",
    -555555555: "controlled estimate, no sampling error",
    -333333333: "median falls in the lowest or highest interval",
    -222222222: "margin of error could not be computed",
}


def read(name, cols):
    return pd.read_csv(RAW / name, sep="|", dtype=str, usecols=cols, encoding="utf-8-sig")


def report(df, step, lines):
    pop = pd.to_numeric(df["population"]).sum()
    msg = f"rows {len(df):,}; columns {df.shape[1]}; population total {pop:,.0f}"
    print(f"[{step}] {msg}")
    lines.append(f"- check after {step}: {msg}")


def convert(df, src, dst, lines):
    raw = pd.to_numeric(df[src])
    counts = raw[raw < 0].value_counts().to_dict()
    unknown = set(counts) - set(ACS_CODES)
    if unknown:
        sys.exit(f"{src}: unknown negative codes {unknown}; stopping")
    df[dst] = raw.where(raw >= 0).astype("Int64")
    blank = int(df[src].isna().sum())
    parts = [f"{code} ({ACS_CODES[code]}): {n:,}" for code, n in counts.items()]
    changed = sum(counts.values())
    detail = "; ".join(parts) if parts else "no codes found"
    lines.append(
        f"- {src}: converted to number in new column {dst}; codes set to missing, "
        f"{changed:,} rows affected ({detail}); {blank:,} rows had no value in the source file; "
        f"{int(df[dst].notna().sum()):,} rows have a value"
    )
    print(lines[-1])


def main():
    lines = [f"\n## {date.today()} Build base county table (script scripts/build_county_base.py)"]

    geo = read(f"Geos20235YR_{PULL}.txt", ["SUMLEVEL", "STUSAB", "STATE", "GEO_ID", "NAME", "TL_GEO_ID"])
    geo = geo[geo["SUMLEVEL"] == "050"].drop(columns="SUMLEVEL")
    geo = geo.rename(columns={"STUSAB": "state_abbr", "STATE": "state_fips", "NAME": "county_name", "TL_GEO_ID": "fips"})

    pop = read(f"acsdt5y2023-b01003_{PULL}.dat", ["GEO_ID", "B01003_E001"]).rename(columns={"B01003_E001": "population"})
    rent = read(f"acsdt5y2023-b25064_{PULL}.dat", ["GEO_ID", "B25064_E001", "B25064_M001"]).rename(
        columns={"B25064_E001": "rent_raw", "B25064_M001": "rent_moe_raw"})
    earn = read(f"acsdt5y2023-b20004_{PULL}.dat", ["GEO_ID", "B20004_E005", "B20004_M005"]).rename(
        columns={"B20004_E005": "earn_bach_raw", "B20004_M005": "earn_bach_moe_raw"})

    df = geo
    for name, t in [("population", pop), ("rent", rent), ("earnings", earn)]:
        df = df.merge(t, on="GEO_ID", how="left", validate="one_to_one")
        col = t.columns[1]
        lines.append(f"- join {name} by GEO_ID: {int(df[col].notna().sum()):,} of {len(df):,} counties matched")
        print(lines[-1])

    assert df["fips"].str.fullmatch(r"\d{5}").all(), "FIPS must be 5-digit text"
    assert (df["GEO_ID"].str[-5:] == df["fips"]).all()
    df = df[["fips", "state_fips", "state_abbr", "county_name", "GEO_ID", "population",
             "rent_raw", "rent_moe_raw", "earn_bach_raw", "earn_bach_moe_raw"]]
    report(df, "build", lines)

    convert(df, "rent_raw", "rent_usd", lines)
    report(df, "step 1 rent", lines)
    convert(df, "earn_bach_raw", "earn_bach_usd", lines)
    report(df, "step 2 earnings", lines)

    df.to_csv(OUT, index=False)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
