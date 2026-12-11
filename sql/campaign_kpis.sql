-- The same campaign KPIs in T-SQL, as they run on Azure SQL after the daily API load.
-- stg.orders_attributed holds one row per order with its matched campaign_name (NULL if not Meta Ads).
WITH spend AS (
    SELECT campaign_name, SUM(spend) AS spend, SUM(impressions) AS impressions, SUM(clicks) AS clicks
    FROM dbo.meta_ads_daily
    WHERE [date] BETWEEN @from AND @to
    GROUP BY campaign_name
), rev AS (
    SELECT campaign_name, COUNT(*) AS orders, SUM(total_price) AS revenue
    FROM dbo.orders_attributed
    WHERE order_date BETWEEN @from AND @to AND campaign_name IS NOT NULL
    GROUP BY campaign_name
)
SELECT s.campaign_name,
       s.spend,
       ISNULL(r.orders, 0)                          AS orders,
       ISNULL(r.revenue, 0)                         AS revenue,
       ISNULL(r.revenue, 0) / NULLIF(s.spend, 0)    AS roas,
       s.spend / NULLIF(r.orders, 0)                AS cpa,
       100.0 * s.clicks / NULLIF(s.impressions, 0)  AS ctr_pct,
       100.0 * r.orders / NULLIF(s.clicks, 0)       AS cvr_pct
FROM spend s
LEFT JOIN rev r ON r.campaign_name = s.campaign_name
ORDER BY roas DESC;
