"""Checks on the pediatric NEISS table that a truncated or damaged download would fail.

Prints one line per check and exits 1 if any fails. Usage: python check_table.py <out_dir of etl.py>
"""
import sys
from pathlib import Path

import pandas as pd


def main(tab_dir):
    tab = Path(tab_dir)
    rep = pd.read_csv(tab / "etl_report.csv")
    df = pd.read_parquet(tab / "neiss_pediatric.parquet", columns=["year", "month", "narrative", "psu", "case"])
    ok = True

    def check(name, passed, detail):
        nonlocal ok
        ok &= bool(passed)
        print("%s  %s: %s" % ("PASS" if passed else "FAIL", name, detail))

    years = sorted(rep["year"])
    check("every year 1997-2024 present", years == list(range(1997, 2025)), "%d years, %d-%d" % (len(years), years[0], years[-1]))
    per_month = df.groupby("month").size()
    months = pd.period_range("1997-01", "2024-12", freq="M").astype(str)
    missing = [m for m in months if m not in per_month.index]
    check("every calendar month has cases", not missing, "missing: %s" % (missing or "none"))
    # a truncated file loses its last months: compare each month with the same month in adjacent years
    by = per_month.rename_axis("month").reset_index(name="n")
    by["y"] = by["month"].str[:4].astype(int)
    by["mm"] = by["month"].str[5:]
    piv = by.pivot(index="y", columns="mm", values="n")
    neighbour = (piv.shift(1).fillna(piv.shift(-1)) + piv.shift(-1).fillna(piv.shift(1))) / 2
    ratio = (piv / neighbour)
    low = [(int(y), mm, round(float(ratio.loc[y, mm]), 2)) for y in ratio.index for mm in ratio.columns
           if pd.notna(ratio.loc[y, mm]) and ratio.loc[y, mm] < 0.6]
    # spring 2020 is a real drop (pandemic), so it is reported but does not fail the check
    real = [x for x in low if not (x[0] == 2020 and x[1] in ("03", "04", "05"))]
    check("no month below 60% of the same month in adjacent years", not real,
          "low months: %s" % (low or "none"))
    rows = rep.set_index("year")["rows"]
    jump = (rows / rows.shift(1)).dropna()
    odd = jump[(jump < 0.75) | (jump > 1.35)]
    check("rows per year change by less than 25-35% year to year", odd.empty, "outside range: %s" % odd.round(2).to_dict())
    # the analysed table is what matters; duplicates among adult rows of the raw files are reported only
    dup_ped = int(df.duplicated(["year", "case"]).sum())
    check("no duplicate case numbers in the pediatric table", dup_ped == 0,
          "%d duplicates (raw files, all ages: %d)" % (dup_ped, int(rep["duplicate_cases"].sum())))
    share_bad = rep["bad_dates"].sum() / rep["rows"].sum()
    check("unparseable dates below 0.1%", share_bad < 0.001, "%.5f%%" % (100 * share_bad))
    empty = int((df["narrative"].str.len() == 0).sum())
    check("empty pediatric narratives below 0.1%", empty / len(df) < 0.001, "%d of %d" % (empty, len(df)))
    check("hospital field present", df["psu"].notna().mean() > 0.999, "%.4f non-missing" % df["psu"].notna().mean())
    print("pediatric rows: %d; rows per year min %d max %d; mean narrative length by year: %s" % (
        len(df), rep["pediatric_rows"].min(), rep["pediatric_rows"].max(),
        rep.set_index("year")["mean_narrative_chars_pediatric"].to_dict()))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(sys.argv[1])
