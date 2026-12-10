"""Build one pediatric NEISS table from the annual CPSC files.

Reads every neissYYYY.tsv / neissYYYY.xlsx in <raw_dir>, harmonises column names across years,
keeps patients under 18 (NEISS codes ages under 2 years as 200 + months), joins the narrative
fields into one upper-case string and writes <out_dir>/neiss_pediatric.parquet plus a per-year
quality table <out_dir>/etl_report.csv.

Usage: python etl.py <raw_dir> <out_dir>
"""
import re
import sys
from pathlib import Path

import pandas as pd

KEEP = ["case", "date", "age_raw", "sex", "body_part", "diagnosis", "disposition", "location",
        "product_1", "product_2", "product_3", "stratum", "psu", "weight", "narrative"]


def norm(col):
    return re.sub(r"[^a-z0-9]+", "_", str(col).strip().strip('"').lower()).strip("_")


def read_year(path):
    if path.suffix == ".tsv":
        df = pd.read_csv(path, sep="\t", dtype=str, encoding="latin-1", quoting=3)
        df = df.apply(lambda s: s.str.strip('"'))
    else:
        df = pd.read_excel(path, dtype=str, engine="calamine")
    df.columns = [norm(c) for c in df.columns]
    narr = [c for c in df.columns if c.startswith("narr")]
    out = pd.DataFrame({
        "case": df["cpsc_case_number"],
        "date": pd.to_datetime(df["treatment_date"], errors="coerce"),
        "age_raw": pd.to_numeric(df["age"], errors="coerce"),
        "sex": df.get("sex"),
        "body_part": df.get("body_part"),
        "diagnosis": df.get("diagnosis"),
        "disposition": df.get("disposition"),
        "location": df.get("location"),
        "product_1": df.get("product_1"),
        "product_2": df.get("product_2"),
        "product_3": df.get("product_3") if "product_3" in df.columns else None,
        "stratum": df.get("stratum"),
        "psu": df.get("psu"),
        "weight": pd.to_numeric(df["weight"], errors="coerce"),
        "narrative": df[narr].fillna("").agg(" ".join, axis=1).str.upper()
                             .str.replace(r"\s+", " ", regex=True).str.strip(),
    })
    return out[KEEP], narr


def main(raw_dir, out_dir):
    raw, out = Path(raw_dir), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for p in sorted(raw.glob("neiss[0-9][0-9][0-9][0-9].*")):
        if p.suffix in (".tsv", ".xlsx"):
            year = int(p.stem[-4:])
            # prefer the tab-separated file when a year has both formats
            if year not in files or p.suffix == ".tsv":
                files[year] = p
    parts, report = [], []
    for year, p in sorted(files.items()):
        try:
            df, narr = read_year(p)
        except pd.errors.ParserError as e:
            # a stray tab inside a narrative breaks the tab-separated file; the spreadsheet has the same rows
            alt = p.with_suffix(".xlsx")
            if p.suffix != ".tsv" or not alt.exists():
                raise
            print("falling back to %s: %s" % (alt.name, e), flush=True)
            p = alt
            df, narr = read_year(p)
        n_all = len(df)
        bad_date = int(df["date"].isna().sum())
        wrong_year = int((df["date"].dt.year != year).sum()) - bad_date
        age = df["age_raw"]
        # under 2 years: 201..223 (months); 2..17 years: the number itself; 0 = not recorded
        ped = df[((age >= 2) & (age < 18)) | ((age >= 201) & (age <= 223))].copy()
        ped["age_years"] = ped["age_raw"].where(ped["age_raw"] < 200, (ped["age_raw"] - 200) / 12.0)
        ped["year"] = year
        report.append({
            "year": year, "file": p.name, "rows": n_all, "pediatric_rows": len(ped),
            "narrative_fields": ";".join(narr), "bad_dates": bad_date, "dates_outside_year": wrong_year,
            "age_zero_or_missing": int(((age == 0) | age.isna()).sum()),
            "duplicate_cases": int(df["case"].duplicated().sum()),
            "empty_narratives_pediatric": int((ped["narrative"] == "").sum()),
            "mean_narrative_chars_pediatric": round(float(ped["narrative"].str.len().mean()), 1),
            "missing_weight": int(df["weight"].isna().sum()),
        })
        parts.append(ped)
        print(report[-1], flush=True)
    allp = pd.concat(parts, ignore_index=True)
    allp = allp.dropna(subset=["date"])
    allp["month"] = allp["date"].dt.to_period("M").astype(str)
    allp.to_parquet(out / "neiss_pediatric.parquet", index=False)
    pd.DataFrame(report).to_csv(out / "etl_report.csv", index=False)
    print("wrote", len(allp), "pediatric rows,", allp["year"].nunique(), "years")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
