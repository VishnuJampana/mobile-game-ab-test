-- Q1. The core A/B table: one row per variant with everything the statistical tests need.
-- SQL does the aggregation; Python (src/abtest/stats.py) runs the tests on these counts.
-- Skills shown: conditional aggregation, share of total with a window function.

SELECT
    version,
    COUNT(*)                                                    AS users,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)          AS pct_of_users,
    SUM(retention_1)                                            AS d1_retained,
    ROUND(100.0 * SUM(retention_1) / COUNT(*), 2)               AS d1_rate_pct,
    SUM(retention_7)                                            AS d7_retained,
    ROUND(100.0 * SUM(retention_7) / COUNT(*), 2)               AS d7_rate_pct,
    ROUND(AVG(rounds_capped), 2)                                AS avg_rounds_capped
FROM ab_users
GROUP BY version
ORDER BY version;
