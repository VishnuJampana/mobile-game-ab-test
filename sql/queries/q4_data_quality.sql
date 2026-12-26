-- Q4. Data-quality scorecard. Run before trusting any test result.

WITH totals AS (SELECT COUNT(*) AS n FROM ab_users),
metrics AS (
    SELECT 'players with 0 rounds (installed, never played)' AS metric,
           SUM(sum_gamerounds = 0) AS value FROM ab_users
    UNION ALL
    SELECT '0 rounds but marked retained on day 1 (inconsistent?)',
           SUM(sum_gamerounds = 0 AND retention_1 = 1) FROM ab_users
    UNION ALL
    SELECT 'retained on day 7 but not on day 1',
           SUM(retention_7 = 1 AND retention_1 = 0) FROM ab_users
    UNION ALL
    SELECT 'players whose rounds were capped as outliers',
           SUM(rounds_capped < sum_gamerounds) FROM ab_users
    UNION ALL
    SELECT 'players with more than 1,000 rounds',
           SUM(sum_gamerounds > 1000) FROM ab_users
)
SELECT
    metric,
    value,
    ROUND(100.0 * value / n, 2) AS pct_of_users
FROM metrics CROSS JOIN totals;
