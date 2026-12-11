"""Filter step: remove Puerto Rico (state FIPS 72) from the base county table.

Input:  data_clean/county_base_2023.csv   (made by build_county_base.py)
Output: data_clean/county_base_2023_us.csv
Reports rows before and after and the population control total; logs to
output/cleaning_log.md.
"""
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data_clean" / "county_base_2023.csv"
OUT = ROOT / "data_clean" / "county_base_2023_us.csv"
LOG = ROOT / "output" / "cleaning_log.md"
TEXT = {"fips": str, "state_fips": str, "GEO_ID": str}


def main():
    df = pd.read_csv(SRC, dtype=TEXT)
    before, pop_before = len(df), df["population"].sum()
    keep = df["state_fips"] != "72"
    out = df[keep]
    after, pop_after = len(out), out["population"].sum()
    lines = [
        f"\n## {date.today()} Filter: remove Puerto Rico (script scripts/filter_drop_pr.py)",
        f"- filter state_fips == 72: {before - after:,} rows removed (population {pop_before - pop_after:,}); "
        f"rows {before:,} before, {after:,} after",
        f"- check: columns {df.shape[1]} before and {out.shape[1]} after; population total {pop_before:,} before, "
        f"{pop_after:,} after; {out['state_fips'].nunique()} state codes remain",
    ]
    out.to_csv(OUT, index=False)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[1:]))
    print("rent missing", int(out["rent_usd"].isna().sum()), "earnings missing", int(out["earn_bach_usd"].isna().sum()))


if __name__ == "__main__":
    main()
