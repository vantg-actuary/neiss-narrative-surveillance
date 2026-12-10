# Z1. Terms vs product-code detectors within the ingestion class (exploratory)

Exact two-sided sign test on discordant hazards; Holm over all 18 tests. Per-hazard code flags and leads: `codes_per_hazard.csv`.

| Hazard set | Comparison | Terms | Codes | Terms only | Codes only | p | min p | Holm p |
|---|---|---|---|---|---|---|---|---|
| ingestion (7) | terms vs EARS C1, product codes (planned rule) | 3 | 3 | magnet sets, laundry pods | water beads, hand sanitizer | 1.000 | 0.125 | 1.000 |
| ingestion (7) | terms vs EARS C1, product codes (strict rule) | 3 | 0 | magnet sets, laundry pods, melatonin | none | 0.250 | 0.250 | 1.000 |
| ingestion (7) | terms vs EARS C2, product codes (planned rule) | 3 | 3 | magnet sets, laundry pods | water beads, hand sanitizer | 1.000 | 0.125 | 1.000 |
| ingestion (7) | terms vs EARS C2, product codes (strict rule) | 3 | 1 | magnet sets, laundry pods | none | 0.500 | 0.500 | 1.000 |
| ingestion (7) | terms vs EARS C3, product codes (planned rule) | 3 | 5 | laundry pods | water beads, e-cigarettes, hand sanitizer | 0.625 | 0.125 | 1.000 |
| ingestion (7) | terms vs EARS C3, product codes (strict rule) | 3 | 0 | magnet sets, laundry pods, melatonin | none | 0.250 | 0.250 | 1.000 |
| ingestion (7) | terms vs CUSUM, product codes (planned rule) | 3 | 3 | magnet sets, laundry pods | water beads, e-cigarettes | 1.000 | 0.125 | 1.000 |
| ingestion (7) | terms vs CUSUM, product codes (strict rule) | 3 | 1 | magnet sets, laundry pods | none | 0.500 | 0.500 | 1.000 |
| ingestion (7) | terms vs burst, product codes (planned rule) | 3 | 0 | magnet sets, laundry pods, melatonin | none | 0.250 | 0.250 | 1.000 |
| ingestion without H02 (6) | terms vs EARS C1, product codes (planned rule) | 2 | 3 | laundry pods | water beads, hand sanitizer | 1.000 | 0.250 | 1.000 |
| ingestion without H02 (6) | terms vs EARS C1, product codes (strict rule) | 2 | 0 | laundry pods, melatonin | none | 0.500 | 0.500 | 1.000 |
| ingestion without H02 (6) | terms vs EARS C2, product codes (planned rule) | 2 | 3 | laundry pods | water beads, hand sanitizer | 1.000 | 0.250 | 1.000 |
| ingestion without H02 (6) | terms vs EARS C2, product codes (strict rule) | 2 | 1 | laundry pods | none | 1.000 | 1.000 | 1.000 |
| ingestion without H02 (6) | terms vs EARS C3, product codes (planned rule) | 2 | 4 | laundry pods | water beads, e-cigarettes, hand sanitizer | 0.625 | 0.125 | 1.000 |
| ingestion without H02 (6) | terms vs EARS C3, product codes (strict rule) | 2 | 0 | laundry pods, melatonin | none | 0.500 | 0.500 | 1.000 |
| ingestion without H02 (6) | terms vs CUSUM, product codes (planned rule) | 2 | 3 | laundry pods | water beads, e-cigarettes | 1.000 | 0.250 | 1.000 |
| ingestion without H02 (6) | terms vs CUSUM, product codes (strict rule) | 2 | 1 | laundry pods | none | 1.000 | 1.000 | 1.000 |
| ingestion without H02 (6) | terms vs burst, product codes (planned rule) | 2 | 0 | laundry pods, melatonin | none | 0.500 | 0.500 | 1.000 |

## Leads (months) of the code detectors for flagged hazards, strict rule

- CUSUM, product codes: H03 +7.2, H06 +2.1, H09 +12.1, H12 +38.0; median 9.6
- EARS C1, product codes: H09 +13.1; median 13.1
- EARS C2, product codes: H07 +35.0, H09 +13.1, H12 +40.0; median 35.0
- EARS C3, product codes: H06 +1.1, H07 +35.0, H09 +13.1; median 13.1
- burst, product codes: H03 +6.2, H09 +8.1; median 7.1
