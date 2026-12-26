-- Q2. Retention by how much each player played. DESCRIPTIVE ONLY.
-- Warning: rounds played is measured AFTER assignment, so the gate may itself change
-- who lands in which bucket (a "post-treatment" variable). Comparing variants inside a
-- bucket can therefore mislead. Use this to understand the players, not to claim an effect.
-- Skills shown: CASE bucketing with a sort key, grouped rates.

WITH bucketed AS (
    SELECT
        version,
        retention_1,
        retention_7,
        CASE
            WHEN sum_gamerounds = 0               THEN '0 rounds'
            WHEN sum_gamerounds BETWEEN 1 AND 9   THEN '1-9'
            WHEN sum_gamerounds BETWEEN 10 AND 49 THEN '10-49'
            WHEN sum_gamerounds BETWEEN 50 AND 199 THEN '50-199'
            ELSE '200+'
        END AS bucket,
        CASE
            WHEN sum_gamerounds = 0               THEN 1
            WHEN sum_gamerounds BETWEEN 1 AND 9   THEN 2
            WHEN sum_gamerounds BETWEEN 10 AND 49 THEN 3
            WHEN sum_gamerounds BETWEEN 50 AND 199 THEN 4
            ELSE 5
        END AS bucket_order
    FROM ab_users
)
SELECT
    bucket,
    version,
    COUNT(*)                                          AS users,
    ROUND(100.0 * SUM(retention_1) / COUNT(*), 2)     AS d1_rate_pct,
    ROUND(100.0 * SUM(retention_7) / COUNT(*), 2)     AS d7_rate_pct
FROM bucketed
GROUP BY bucket, bucket_order, version
ORDER BY bucket_order, version;
