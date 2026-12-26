-- Q0. Experiment overview: how big is the test and what does the raw data look like?

SELECT
    COUNT(*)                                              AS users,
    COUNT(DISTINCT version)                               AS variants,
    SUM(sum_gamerounds = 0)                               AS zero_round_users,
    ROUND(100.0 * SUM(sum_gamerounds = 0) / COUNT(*), 1)  AS zero_round_pct,
    ROUND(AVG(rounds_capped), 1)                          AS avg_rounds_capped,
    MAX(sum_gamerounds)                                   AS max_rounds_raw
FROM ab_users;
