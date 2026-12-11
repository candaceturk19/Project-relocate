"""Filter step: keep counties with an ACS 2023 population of at least 20,000.

Very small counties give unstable per-person rates (culture per 10,000) and
small-sample ACS estimates (bachelor's earnings), so they are removed.

Input:  data_clean/county_2023_us_factors.csv   (made by join_cbp_culture.py)
Output: data_clean/county_2023_us_factors_pop20k.csv
Reports rows before and after and the population control total; logs to
output/cleaning_log.md.
"""
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data_clean" / "county_2023_us_factors.csv"
OUT = ROOT / "data_clean" / "county_2023_us_factors_pop20k.csv"
LOG = ROOT / "output" / "cleaning_log.md"
TEXT = {"fips": str, "state_fips": str, "GEO_ID": str}
MIN_POP = 20_000
FACTORS = ["rent_usd", "earn_bach_usd", "homicide_per_100k", "culture_per_10k"]


def main():
    df = pd.read_csv(SRC, dtype=TEXT)
    out = df[df["population"] >= MIN_POP]
    has = ", ".join(f"{c} {int(out[c].notna().sum()):,}" for c in FACTORS)
    lines = [
        f"\n## {date.today()} Filter: population at least {MIN_POP:,} (script scripts/filter_min_population.py)",
        f"- filter population >= {MIN_POP:,}: {len(df) - len(out):,} rows removed; rows {len(df):,} before, {len(out):,} after",
        f"- check: columns {df.shape[1]} before and {out.shape[1]} after; population total {df['population'].sum():,} before, "
        f"{out['population'].sum():,} after; counties with a value: {has}; "
        f"all four: {int(out[FACTORS].notna().all(axis=1).sum()):,}",
    ]
    out.to_csv(OUT, index=False)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[1:]))
    print("Benton kept:", (out["fips"] == "05007").any(), "| states:", out["state_fips"].nunique())


if __name__ == "__main__":
    main()
