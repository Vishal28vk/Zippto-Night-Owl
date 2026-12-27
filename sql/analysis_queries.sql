-- Zippto Night Owl | SQL query reference
-- Expected analytical tables: delivered_orders, refunds, experiment_assignment,
-- stores, rider_cost_by_hour. Normalize all timestamps to IST before applying
-- the 00:00–04:00 night window. Replace parameter placeholders for your SQL engine.

-- Q1. Cleaned delivered orders, all 16 weeks
SELECT COUNT(*) AS cleaned_delivered_orders
FROM delivered_orders;

-- Q2. Net GMV by city since launch
SELECT city, SUM(gmv - COALESCE(refund_gmv, 0)) AS net_gmv
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY city
ORDER BY net_gmv DESC;

-- Q3. Night share since launch
SELECT 100.0 * SUM(CASE WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3 THEN 1 ELSE 0 END)
       / NULLIF(COUNT(*), 0) AS night_share_pct
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00';

-- Q4. Gross AOV by night/day
SELECT CASE WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3 THEN 'night' ELSE 'day' END AS band,
       AVG(gmv) AS aov
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;

-- Q5. On-time delivery %
SELECT CASE WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3 THEN 'night' ELSE 'day' END AS band,
       100.0 * AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END) AS on_time_pct
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;

-- Q6. Contribution margin per order.
-- net_revenue must follow the provided assessment definition and cost sheet.
-- Allocate total night store cost across ALL enabled store-nights, including
-- store-nights with zero orders; do not allocate only across active store-nights.
WITH order_economics AS (
  SELECT d.*,
         CASE WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3 THEN 'night' ELSE 'day' END AS band,
         net_revenue_after_discounts
           - rider_cost - packaging_cost AS variable_contribution
  FROM delivered_orders d
  WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
)
SELECT band,
       (SUM(variable_contribution) -
          CASE WHEN band = 'night' THEN :total_enabled_store_night_cost ELSE 0 END)
       / NULLIF(COUNT(*), 0) AS contribution_margin_per_order
FROM order_economics
GROUP BY band;

-- Q7. City with the most negative night contribution margin/order.
-- Apply the same cost allocation methodology city by city, including zero-order
-- enabled store-nights in each city's fixed night-cost denominator.

-- Q8. Night repeat rate among customers with >=1 night order since launch
WITH customer_nights AS (
  SELECT customer_id, COUNT(*) AS night_orders
  FROM delivered_orders
  WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
    AND EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
  GROUP BY customer_id
)
SELECT 100.0 * AVG(CASE WHEN night_orders >= 2 THEN 1.0 ELSE 0.0 END) AS night_repeat_pct
FROM customer_nights;

-- Q9. Refund rate by band
SELECT CASE WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3 THEN 'night' ELSE 'day' END AS band,
       100.0 * SUM(refund_gmv) / NULLIF(SUM(gmv), 0) AS refund_rate_pct
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;

-- Q10. Duplicate raw rows removed (calculate before deduplication)
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_removed
FROM raw_orders;

-- Q11. Raw UTC-stamped rows
SELECT SUM(CASE WHEN created_at LIKE '%Z' THEN 1 ELSE 0 END) AS utc_stamped_rows
FROM raw_orders;

-- Q12. Night orders per assigned user by experiment arm
WITH night_orders AS (
  SELECT customer_id, COUNT(*) AS n_night_orders
  FROM delivered_orders
  WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
    AND EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
  GROUP BY customer_id
)
SELECT a.experiment_group,
       SUM(COALESCE(n.n_night_orders, 0)) * 1.0 / NULLIF(COUNT(DISTINCT a.customer_id), 0)
         AS night_orders_per_assigned_user
FROM experiment_assignment a
LEFT JOIN night_orders n ON n.customer_id = a.customer_id
GROUP BY a.experiment_group;

-- Experiment extensions required by the brief:
-- check balance of pre-treatment covariates; estimate assigned-user conversion,
-- order frequency, AOV and contribution margin by arm; report confidence intervals,
-- significance tests, and weekly treatment effects to assess novelty/decay.
