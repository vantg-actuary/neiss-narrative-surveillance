# Tables

Generated from results.csv; do not edit.

### Table 1. E2 (main): test/recall_before

| Arm | D1 |
|---|---|
| term burst detector (A1) | 0.47 (n=1) |
| product-code burst detector (A2) | 0.12 (n=1) |
| naive term ratio (A3) | 0.59 (n=1) |
| fixed thresholds (B0) | 0.25 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 2. E2 (main): test/recall_12m

| Arm | D1 |
|---|---|
| term burst detector (A1) | 0.29 (n=1) |
| product-code burst detector (A2) | 0.00 (n=1) |
| naive term ratio (A3) | 0.41 (n=1) |
| fixed thresholds (B0) | 0.50 (n=1) |
| C1: A1 over B0 | -0.21 |

Mean +/- sample standard deviation over n runs (seeds) per arm. Rows starting with a claim id give the difference with its 95% interval. Nothing is bold: read differences from the claim rows.

### Table 3. E2 (main): test/n_detected_before

| Arm | D1 |
|---|---|
| term burst detector (A1) | 8.00 (n=1) |
| product-code burst detector (A2) | 2.00 (n=1) |
| naive term ratio (A3) | 10.00 (n=1) |
| fixed thresholds (B0) | 3.00 (n=1) |
| C2: A1 over A2 | +0.35 [0.18, 0.59] |

Mean +/- sample standard deviation over n runs (seeds) per arm. Rows starting with a claim id give the difference with its 95% interval. Nothing is bold: read differences from the claim rows.

### Table 4. E2 (main): test/alert_groups_per_year

| Arm | D1 |
|---|---|
| term burst detector (A1) | 1055.6 (n=1) |
| product-code burst detector (A2) | 12.2 (n=1) |
| naive term ratio (A3) | 2002.9 (n=1) |
| fixed thresholds (B0) | 10.0 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 5. E3 (ablation): test/recall_before

| Arm | D1 |
|---|---|
| term burst detector (A1) | 0.47 (n=1) |
| unigrams only (A4) | 0.24 (n=1) |
| no multiplicity control (A5) | 0.59 (n=1) |
| no hospital rule (A6) | 0.47 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 6. E3 (ablation): test/recall_12m

| Arm | D1 |
|---|---|
| term burst detector (A1) | 0.29 (n=1) |
| unigrams only (A4) | 0.12 (n=1) |
| no multiplicity control (A5) | 0.41 (n=1) |
| no hospital rule (A6) | 0.29 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 7. E3 (ablation): test/n_detected_before

| Arm | D1 |
|---|---|
| term burst detector (A1) | 8.00 (n=1) |
| unigrams only (A4) | 4.00 (n=1) |
| no multiplicity control (A5) | 10.00 (n=1) |
| no hospital rule (A6) | 8.00 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 8. E3 (ablation): test/alert_groups_per_year

| Arm | D1 |
|---|---|
| term burst detector (A1) | 1055.6 (n=1) |
| unigrams only (A4) | 398.4 (n=1) |
| no multiplicity control (A5) | 1585.3 (n=1) |
| no hospital rule (A6) | 1171.9 (n=1) |
| C3: A1 over A5 | +529.6 |

Mean +/- sample standard deviation over n runs (seeds) per arm. Rows starting with a claim id give the difference with its 95% interval. Nothing is bold: read differences from the claim rows.

### Table 9. E5 (sensitivity): test/recall_before

| Arm | D1 |
|---|---|
| term burst detector (A1) | 0.47 (n=1) |
| recent window 6 (V1) | 0.47 (n=1) |
| recent window 24 (V2) | 0.53 (n=1) |
| rate ratio 1.5 (V3) | 0.47 (n=1) |
| rate ratio 3 (V4) | 0.47 (n=1) |
| minimum count 3 (V5) | 0.47 (n=1) |
| minimum count 10 (V6) | 0.41 (n=1) |
| q 0.01 (V7) | 0.41 (n=1) |
| q 0.10 (V8) | 0.53 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 10. E5 (sensitivity): test/recall_12m

| Arm | D1 |
|---|---|
| term burst detector (A1) | 0.29 (n=1) |
| recent window 6 (V1) | 0.29 (n=1) |
| recent window 24 (V2) | 0.35 (n=1) |
| rate ratio 1.5 (V3) | 0.29 (n=1) |
| rate ratio 3 (V4) | 0.29 (n=1) |
| minimum count 3 (V5) | 0.29 (n=1) |
| minimum count 10 (V6) | 0.24 (n=1) |
| q 0.01 (V7) | 0.18 (n=1) |
| q 0.10 (V8) | 0.29 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 11. E5 (sensitivity): test/n_detected_before

| Arm | D1 |
|---|---|
| term burst detector (A1) | 8.00 (n=1) |
| recent window 6 (V1) | 8.00 (n=1) |
| recent window 24 (V2) | 9.00 (n=1) |
| rate ratio 1.5 (V3) | 8.00 (n=1) |
| rate ratio 3 (V4) | 8.00 (n=1) |
| minimum count 3 (V5) | 8.00 (n=1) |
| minimum count 10 (V6) | 7.00 (n=1) |
| q 0.01 (V7) | 7.00 (n=1) |
| q 0.10 (V8) | 9.00 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 12. E5 (sensitivity): test/alert_groups_per_year

| Arm | D1 |
|---|---|
| term burst detector (A1) | 1055.6 (n=1) |
| recent window 6 (V1) | 1027.2 (n=1) |
| recent window 24 (V2) | 1091.4 (n=1) |
| rate ratio 1.5 (V3) | 1097.0 (n=1) |
| rate ratio 3 (V4) | 965.3 (n=1) |
| minimum count 3 (V5) | 939.5 (n=1) |
| minimum count 10 (V6) | 887.0 (n=1) |
| q 0.01 (V7) | 658.9 (n=1) |
| q 0.10 (V8) | 1311.2 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 13. E4 (robustness): test/recall_before

| Arm | D2 |
|---|---|
| term burst detector (A1) | 0.35 (n=1) |
| product-code burst detector (A2) | 0.12 (n=1) |
| fixed thresholds (B0) | 0.25 (n=1) |
| C4: A1 over B0 | +0.10 |

Mean +/- sample standard deviation over n runs (seeds) per arm. Rows starting with a claim id give the difference with its 95% interval. Nothing is bold: read differences from the claim rows.

### Table 14. E4 (robustness): test/recall_12m

| Arm | D2 |
|---|---|
| term burst detector (A1) | 0.29 (n=1) |
| product-code burst detector (A2) | 0.00 (n=1) |
| fixed thresholds (B0) | 0.50 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 15. E4 (robustness): test/n_detected_before

| Arm | D2 |
|---|---|
| term burst detector (A1) | 6.00 (n=1) |
| product-code burst detector (A2) | 2.00 (n=1) |
| fixed thresholds (B0) | 3.00 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

### Table 16. E4 (robustness): test/alert_groups_per_year

| Arm | D2 |
|---|---|
| term burst detector (A1) | 1055.6 (n=1) |
| product-code burst detector (A2) | 12.2 (n=1) |
| fixed thresholds (B0) | 10.0 (n=1) |

Mean +/- sample standard deviation over n runs (seeds) per arm. Nothing is bold: read differences from the claim rows.

