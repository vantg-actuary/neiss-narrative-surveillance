# Y2. Learned ranking combined with topic consolidation (exploratory)

Files: `rank_topics.csv`, `rank_topics_check.csv`. Groups read per year are actual (a month with fewer opening groups than K reads fewer). Without consolidation (X1), GB forward flags 2, 5, 5, 6, 6, 7, 8 and the p-value ranking 2, 3, 3, 3, 4, 6, 7 at K = 1, 2, 3, 5, 10, 20, 50 (12 to 599 groups per year).

Reproduction check against X5 (every opening group read): all match.

## Encoder: transformer

| tau | Ranking | K=1 | K=2 | K=3 | K=5 | K=10 | K=20 | K=50 | All opening groups |
|---|---|---|---|---|---|---|---|---|---|
| 0.5 | GB forward | 0 (0.8/yr) | 0 (1.0/yr) | 0 (1.0/yr) | 0 (1.0/yr) | 0 (1.0/yr) | 0 (1.0/yr) | 0 (1.0/yr) | 0 (1.0/yr) |
| 0.5 | p value | 0 (0.8/yr) | 0 (1.0/yr) | 0 (1.0/yr) | 0 (1.0/yr) | 0 (1.0/yr) | 0 (1.0/yr) | 0 (1.0/yr) | 0 (1.0/yr) |
| 0.6 | GB forward | 0 (2.2/yr) | 0 (2.7/yr) | 0 (2.8/yr) | 0 (2.8/yr) | 0 (3.0/yr) | 0 (3.0/yr) | 0 (3.0/yr) | 0 (3.0/yr) |
| 0.6 | p value | 0 (2.2/yr) | 0 (2.7/yr) | 0 (2.8/yr) | 0 (2.8/yr) | 0 (3.0/yr) | 0 (3.0/yr) | 0 (3.0/yr) | 0 (3.0/yr) |
| 0.7 | GB forward | 1 (6.4/yr) | 1 (9.6/yr) | 1 (11.4/yr) | 1 (13.6/yr) | 1 (15.3/yr) | 1 (15.9/yr) | 1 (16.0/yr) | 1 (16.0/yr) |
| 0.7 | p value | 1 (6.4/yr) | 1 (9.6/yr) | 1 (11.4/yr) | 1 (13.6/yr) | 1 (15.3/yr) | 1 (15.9/yr) | 1 (16.0/yr) | 1 (16.0/yr) |
| 0.8 | GB forward | 4 (11.2/yr) | 4 (21.8/yr) | 4 (31.6/yr) | 5 (48.6/yr) | 5 (74.5/yr) | 5 (92.9/yr) | 5 (100.8/yr) | 5 (101.0/yr) |
| 0.8 | p value | 0 (11.2/yr) | 1 (21.8/yr) | 2 (31.6/yr) | 4 (48.6/yr) | 5 (74.5/yr) | 5 (92.9/yr) | 5 (100.8/yr) | 5 (101.0/yr) |
| 0.9 | GB forward | 3 (12.0/yr) | 4 (24.0/yr) | 4 (36.0/yr) | 5 (60.0/yr) | 6 (120.0/yr) | 7 (237.1/yr) | 8 (511.6/yr) | 8 (593.2/yr) |
| 0.9 | p value | 1 (12.0/yr) | 1 (24.0/yr) | 1 (36.0/yr) | 1 (60.0/yr) | 4 (120.0/yr) | 5 (237.1/yr) | 8 (511.6/yr) | 8 (593.2/yr) |

## Encoder: lsa

| tau | Ranking | K=1 | K=2 | K=3 | K=5 | K=10 | K=20 | K=50 | All opening groups |
|---|---|---|---|---|---|---|---|---|---|
| 0.5 | GB forward | 0 (2.0/yr) | 0 (2.9/yr) | 0 (3.5/yr) | 0 (4.4/yr) | 0 (5.4/yr) | 0 (6.3/yr) | 0 (6.7/yr) | 0 (6.7/yr) |
| 0.5 | p value | 0 (2.0/yr) | 0 (2.9/yr) | 0 (3.5/yr) | 0 (4.4/yr) | 0 (5.4/yr) | 0 (6.3/yr) | 0 (6.7/yr) | 0 (6.7/yr) |
| 0.6 | GB forward | 0 (7.3/yr) | 0 (12.0/yr) | 0 (15.3/yr) | 0 (19.8/yr) | 0 (24.4/yr) | 0 (27.4/yr) | 0 (29.3/yr) | 0 (29.3/yr) |
| 0.6 | p value | 0 (7.3/yr) | 0 (12.0/yr) | 0 (15.3/yr) | 0 (19.8/yr) | 0 (24.4/yr) | 0 (27.4/yr) | 0 (29.3/yr) | 0 (29.3/yr) |
| 0.7 | GB forward | 0 (11.6/yr) | 0 (22.4/yr) | 0 (32.7/yr) | 0 (52.1/yr) | 1 (89.9/yr) | 1 (130.7/yr) | 1 (151.5/yr) | 1 (152.3/yr) |
| 0.7 | p value | 0 (11.6/yr) | 0 (22.4/yr) | 0 (32.7/yr) | 0 (52.1/yr) | 1 (89.9/yr) | 1 (130.7/yr) | 1 (151.5/yr) | 1 (152.3/yr) |
| 0.8 | GB forward | 3 (12.0/yr) | 4 (24.0/yr) | 4 (36.0/yr) | 4 (60.0/yr) | 4 (119.4/yr) | 4 (229.6/yr) | 4 (437.1/yr) | 4 (462.5/yr) |
| 0.8 | p value | 0 (12.0/yr) | 1 (24.0/yr) | 2 (36.0/yr) | 3 (60.0/yr) | 3 (119.4/yr) | 3 (229.6/yr) | 4 (437.1/yr) | 4 (462.5/yr) |
| 0.9 | GB forward | 2 (12.0/yr) | 3 (24.0/yr) | 3 (36.0/yr) | 5 (60.0/yr) | 5 (120.0/yr) | 6 (240.0/yr) | 7 (588.1/yr) | 7 (856.5/yr) |
| 0.9 | p value | 1 (12.0/yr) | 2 (24.0/yr) | 2 (36.0/yr) | 2 (60.0/yr) | 5 (120.0/yr) | 5 (240.0/yr) | 6 (588.1/yr) | 7 (856.5/yr) |
