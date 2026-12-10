# Y4 diagnostic: first matched product-code alerts of EARS and CUSUM (post hoc)

Written after the Y4 results were read. File: `surveillance_diag.csv`. One row per detector and hazard: the first alert that the planned code matching rule (hazard cases at least 25% of the code's 12-month excess, the excess floored at 1 case) attributes to the hazard.

| Detector | Hazard | Month | Code | Lead | Code cases, 12 mo | Expected | Excess | Hazard cases, 12 mo | Hazard cases, alert month | Code cases, alert month |
|---|---|---|---|---|---|---|---|---|---|---|
| EARS C1, product codes | H01 | 2010-01 | 921 | +34.5 | 99 | 104.4 | -5.4 | 2 | 0 | 13 |
| EARS C1, product codes | H02 | 2016-03 | 1616 | -70.1 | 2035 | 2113.1 | -78.1 | 1 | 0 | 188 |
| EARS C1, product codes | H03 | 2016-03 | 1842 | +3.2 | 7430 | 7733.6 | -303.6 | 1 | 0 | 710 |
| EARS C1, product codes | H04 | 2017-06 | 264 | +6.8 | 166 | 177.7 | -11.7 | 1 | 1 | 18 |
| EARS C1, product codes | H05 | 2013-10 | 934 | -12.4 | 20 | 12.1 | +7.9 | 3 | 1 | 5 |
| EARS C1, product codes | H06 | 2001-04 | 1233 | +184.1 | 2363 | 2452.3 | -89.3 | 1 | 0 | 329 |
| EARS C1, product codes | H07 | 2002-01 | 3217 | +51.0 | 505 | 563.3 | -58.3 | 3 | 0 | 55 |
| EARS C1, product codes | H09 | 2003-07 | 5042 | +13.1 | 81 | 59.7 | +21.3 | 13 | 3 | 18 |
| EARS C1, product codes | H10 | 2014-05 | 1932 | -3.9 | 151 | 117.1 | +33.9 | 14 | 6 | 22 |
| EARS C1, product codes | H11 | 2019-07 | 1931 | -73.0 | 848 | 916.1 | -68.1 | 1 | 0 | 93 |
| EARS C1, product codes | H12 | 2014-08 | 1931 | +60.0 | 1030 | 1114.8 | -84.8 | 18 | 3 | 107 |
| EARS C1, product codes | H14 | 2022-04 | 5006 | -34.7 | 42 | 38.0 | +4.0 | 1 | 0 | 4 |
| EARS C1, product codes | H15 | 2003-09 | 1135 | +40.1 | 526 | 561.5 | -35.5 | 1 | 0 | 57 |
| EARS C1, product codes | H17 | 2007-05 | 5040 | -56.4 | 8670 | 10191.3 | -1521.3 | 1 | 0 | 1288 |
| EARS C2, product codes | H01 | 2010-01 | 921 | +34.5 | 99 | 104.4 | -5.4 | 2 | 0 | 13 |
| EARS C2, product codes | H02 | 2017-05 | 1345 | -84.1 | 315 | 269.2 | +45.8 | 12 | 1 | 39 |
| EARS C2, product codes | H03 | 2016-03 | 1842 | +3.2 | 7430 | 7733.6 | -303.6 | 1 | 0 | 710 |
| EARS C2, product codes | H04 | 2017-07 | 264 | +5.8 | 169 | 176.2 | -7.2 | 1 | 0 | 22 |
| EARS C2, product codes | H05 | 2013-10 | 934 | -12.4 | 20 | 12.1 | +7.9 | 3 | 1 | 5 |
| EARS C2, product codes | H06 | 2012-04 | 1233 | +52.1 | 2696 | 2768.9 | -72.9 | 8 | 1 | 398 |
| EARS C2, product codes | H07 | 2001-04 | 3217 | +60.0 | 498 | 607.0 | -109.0 | 1 | 1 | 57 |
| EARS C2, product codes | H09 | 2003-07 | 5042 | +13.1 | 81 | 59.7 | +21.3 | 13 | 3 | 18 |
| EARS C2, product codes | H10 | 2014-05 | 1932 | -3.9 | 151 | 117.1 | +33.9 | 14 | 6 | 22 |
| EARS C2, product codes | H11 | 2019-07 | 1931 | -73.0 | 848 | 916.1 | -68.1 | 1 | 0 | 93 |
| EARS C2, product codes | H12 | 2016-04 | 1931 | +40.0 | 1032 | 1028.9 | +3.1 | 36 | 8 | 110 |
| EARS C2, product codes | H14 | 2024-05 | 1237 | -59.7 | 93 | 141.5 | -48.5 | 1 | 1 | 13 |
| EARS C2, product codes | H15 | 2003-11 | 1135 | +38.1 | 560 | 557.9 | +2.1 | 1 | 0 | 55 |
| EARS C2, product codes | H17 | 2013-07 | 5040 | -130.4 | 7118 | 7851.0 | -733.0 | 3 | 0 | 969 |
| EARS C2, product codes | H18 | 2020-10 | 5021 | -12.0 | 267 | 250.5 | +16.5 | 7 | 0 | 32 |
| EARS C2, product codes | H19 | 2006-08 | 1261 | +52.0 | 112 | 128.1 | -16.1 | 1 | 0 | 24 |
| EARS C3, product codes | H01 | 2010-01 | 921 | +34.5 | 99 | 104.4 | -5.4 | 2 | 0 | 13 |
| EARS C3, product codes | H02 | 2010-04 | 428 | +0.9 | 167 | 170.6 | -3.6 | 4 | 0 | 21 |
| EARS C3, product codes | H03 | 2016-01 | 1884 | +5.2 | 3988 | 4038.3 | -50.3 | 5 | 2 | 359 |
| EARS C3, product codes | H04 | 2018-08 | 1647 | -7.2 | 155 | 177.0 | -22.0 | 1 | 0 | 21 |
| EARS C3, product codes | H05 | 2013-08 | 934 | -10.4 | 16 | 12.5 | +3.5 | 2 | 0 | 3 |
| EARS C3, product codes | H06 | 2010-05 | 1233 | +75.1 | 2748 | 3066.3 | -318.3 | 2 | 1 | 413 |
| EARS C3, product codes | H07 | 2001-04 | 3217 | +60.0 | 498 | 607.0 | -109.0 | 1 | 1 | 57 |
| EARS C3, product codes | H09 | 2003-07 | 5042 | +13.1 | 81 | 59.7 | +21.3 | 13 | 3 | 18 |
| EARS C3, product codes | H10 | 2003-05 | 955 | +128.1 | 16 | 25.8 | -9.8 | 1 | 0 | 6 |
| EARS C3, product codes | H11 | 2019-07 | 1931 | -73.0 | 848 | 916.1 | -68.1 | 1 | 0 | 93 |
| EARS C3, product codes | H12 | 2012-07 | 1135 | +85.0 | 454 | 506.4 | -52.4 | 1 | 0 | 50 |
| EARS C3, product codes | H14 | 2024-05 | 1237 | -59.7 | 93 | 141.5 | -48.5 | 1 | 1 | 13 |
| EARS C3, product codes | H15 | 2000-07 | 977 | +78.1 | 13 | 20.4 | -7.4 | 1 | 0 | 4 |
| EARS C3, product codes | H17 | 2003-07 | 5040 | -10.4 | 10496 | 11361.7 | -865.7 | 1 | 0 | 1481 |
| EARS C3, product codes | H18 | 2018-06 | 5021 | +16.1 | 304 | 320.1 | -16.1 | 8 | 1 | 31 |
| EARS C3, product codes | H19 | 2006-08 | 1261 | +52.0 | 112 | 128.1 | -16.1 | 1 | 0 | 24 |
| CUSUM, product codes | H01 | 2012-05 | 921 | +6.6 | 74 | 88.6 | -14.6 | 1 | 0 | 17 |
| CUSUM, product codes | H02 | 2019-07 | 1345 | -110.1 | 375 | 297.3 | +77.7 | 27 | 5 | 38 |
| CUSUM, product codes | H03 | 2015-11 | 5042 | +7.2 | 110 | 91.0 | +19.0 | 7 | 6 | 19 |
| CUSUM, product codes | H05 | 2013-10 | 934 | -12.4 | 20 | 12.1 | +7.9 | 3 | 1 | 5 |
| CUSUM, product codes | H06 | 2016-06 | 1233 | +2.1 | 3228 | 2570.3 | +657.7 | 176 | 20 | 338 |
| CUSUM, product codes | H07 | 2004-09 | 1615 | +19.0 | 954 | 970.5 | -16.5 | 1 | 0 | 104 |
| CUSUM, product codes | H09 | 2003-08 | 5042 | +12.1 | 103 | 59.7 | +43.3 | 15 | 3 | 25 |
| CUSUM, product codes | H10 | 2010-08 | 1134 | +41.1 | 57 | 58.9 | -1.9 | 1 | 0 | 13 |
| CUSUM, product codes | H11 | 2016-11 | 4057 | -41.0 | 5604 | 5717.6 | -113.6 | 1 | 0 | 508 |
| CUSUM, product codes | H12 | 2016-06 | 1135 | +38.0 | 464 | 432.1 | +31.9 | 9 | 0 | 44 |
| CUSUM, product codes | H15 | 2011-12 | 1932 | -58.9 | 130 | 113.4 | +16.6 | 12 | 3 | 20 |
| CUSUM, product codes | H17 | 2019-07 | 3215 | -202.4 | 46 | 50.1 | -4.1 | 3 | 0 | 14 |
| CUSUM, product codes | H18 | 2024-11 | 4056 | -61.0 | 1385 | 1398.2 | -13.2 | 2 | 0 | 144 |

Among first matches dated before reference: 35; with a 12-month excess below 1 case (so the floor applies): 26; with at most 2 hazard-matched cases in the 12-month window: 21.
