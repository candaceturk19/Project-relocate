"""Join the County Health Rankings 2025 homicide rate to the county table.

Inputs:
  data_clean/county_base_2023_us.csv                 (made by filter_drop_pr.py)
  data_raw/chr_analytic_data2025_v3_2026-12-08.csv   (never changed)
Output: data_clean/county_2023_us_safety.csv

Measure: v015_rawvalue, deaths due to homicide per 100,000 population,
NCHS mortality files and Census population estimates, 2016-2022
(CHR 2025 workbook, sheet "Addtl Measure Sources & Years").

Steps (logged in output/cleaning_log.md; no row removed; control total population):
  1. join: county rows of the CHR file (countycode != 000) left-joined by 5-digit FIPS text.
  2. homicide_per_100k from homicide_raw: text -> decimal; blank (suppressed by CHR) stays missing.
Counties with a missing homicide rate are left in the table. Per the project
decision they are dropped from the safety score only, not from the ranking.
"""
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "data_clean" / "county_base_2023_us.csv"
CHR = ROOT / "data_raw" / "chr_analytic_data2025_v3_2026-12-08.csv"
OUT = ROOT / "data_clean" / "county_2023_us_safety.csv"
LOG = ROOT / "output" / "cleaning_log.md"
TEXT = {"fips": str, "state_fips": str, "GEO_ID": str}


def check(df, step, lines):
    msg = f"rows {len(df):,}; columns {df.shape[1]}; population total {df['population'].sum():,}"
    lines.append(f"- check after {step}: {msg}")
    print(lines[-1])


def main():
    lines = [f"\n## {date.today()} Join CHR 2025 homicide rate (script scripts/join_chr_homicide.py)"]
    base = pd.read_csv(BASE, dtype=TEXT)
    check(base, "load", lines)

    # CHR CSV: first line is labels, second line is variable names.
    chr_ = pd.read_csv(CHR, skiprows=[0], dtype=str, encoding="latin-1",
                       usecols=["fipscode", "countycode", "county", "v015_rawvalue", "v015_numerator"])
    chr_ = chr_[chr_["countycode"] != "000"]
    assert chr_["fipscode"].str.fullmatch(r"\d{5}").all() and chr_["fipscode"].is_unique
    chr_ = chr_.rename(columns={"fipscode": "fips", "county": "chr_county_name",
                                "v015_rawvalue": "homicide_raw", "v015_numerator": "homicide_deaths_raw"})
    chr_ = chr_.drop(columns="countycode")

    df = base.merge(chr_, on="fips", how="left", validate="one_to_one", indicator=True)
    in_chr = int((df["_merge"] == "both").sum())
    not_in_chr = df.loc[df["_merge"] == "left_only", "county_name"].tolist()
    chr_only = sorted(set(chr_["fips"]) - set(base["fips"]))
    df = df.drop(columns="_merge")
    lines.append(
        f"- join CHR by fips: {in_chr:,} of {len(df):,} counties found in the CHR file; "
        f"{len(not_in_chr)} not found ({'; '.join(not_in_chr) or 'none'}); "
        f"{len(chr_only)} CHR counties not in our table ({', '.join(chr_only) or 'none'})"
    )
    print(lines[-1])
    check(df, "step 1 join", lines)

    df["homicide_per_100k"] = pd.to_numeric(df["homicide_raw"])
    blank = int(df["homicide_raw"].isna().sum())
    lines.append(
        f"- homicide_raw: converted to decimal in new column homicide_per_100k; blank (suppressed) values stay missing; "
        f"{int(df['homicide_per_100k'].notna().sum()):,} rows have a value, {blank:,} rows are missing; no codes found"
    )
    print(lines[-1])
    check(df, "step 2 homicide", lines)

    df.to_csv(OUT, index=False)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
