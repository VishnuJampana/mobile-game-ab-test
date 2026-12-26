-- Q3. Retention funnel: of the players who came back on day 1, how many were still around on day 7?
-- Separates "fewer people return at all" from "returners drop off faster".

SELECT
    version,
    SUM(retention_1)                                                          AS d1_retained,
    SUM(retention_1 = 1 AND retention_7 = 1)                                  AS retained_d1_and_d7,
    ROUND(100.0 * SUM(retention_1 = 1 AND retention_7 = 1) / SUM(retention_1), 2)
                                                                              AS d7_given_d1_pct,
    SUM(retention_1 = 0 AND retention_7 = 1)                                  AS d7_without_d1
FROM ab_users
GROUP BY version
ORDER BY version;
