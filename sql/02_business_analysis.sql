-- =====================================================
-- 02_BUSINESS_ANALYSIS.SQL
-- E-COMMERCE DATA ANALYSIS PROJECT (Olist)
-- =====================================================
-- NOTES
-- * Revenue = SUM(order_items.price), delivered orders only (excludes freight),
--   except Q7, which uses payment_value (includes freight).
-- * Customers are counted with customer_unique_id, because customer_id changes per order.
-- * Currency is Brazilian real (R$).
-- =====================================================

-- Q1. Overall business performance
SELECT
    COUNT(DISTINCT o.order_id)                          AS total_orders,
    ROUND(SUM(oi.price), 2)                             AS total_revenue,
    ROUND(SUM(oi.price) / COUNT(DISTINCT o.order_id), 2) AS average_order_value,
    COUNT(DISTINCT c.customer_unique_id)                AS unique_customers
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN customers c    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered';

-- FINDING: Delivered orders generated R$13.22M in product revenue (excluding freight) from 96,478 orders and 93,358 unique customers, with an average order value of R$137.04. At only ~1.03 orders per customer, revenue comes almost entirely from first-time buyers.

-- Q2. Monthly sales performance
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS yearmonth,
    COUNT(DISTINCT o.order_id)                       AS total_orders,
    ROUND(SUM(oi.price), 2)                          AS total_revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY yearmonth
ORDER BY yearmonth;

-- Q3. Top 10 product categories by revenue
SELECT
    c.product_category_name_english AS product_category,
    ROUND(SUM(oi.price), 2)         AS total_revenue
FROM order_items oi
JOIN orders o   ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation c ON p.product_category_name = c.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY c.product_category_name_english
ORDER BY total_revenue DESC
LIMIT 10;

-- Q4. Monthly customer cohort retention
WITH customer_first_purchase AS (
    SELECT
        c.customer_unique_id,
        MIN(o.order_purchase_timestamp) AS first_purchase_date
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
customer_monthly_activity AS (
    SELECT DISTINCT
        c.customer_unique_id,
        DATE_FORMAT(fp.first_purchase_date, '%Y-%m') AS cohort_month,
        PERIOD_DIFF(
            DATE_FORMAT(o.order_purchase_timestamp, '%Y%m'),
            DATE_FORMAT(fp.first_purchase_date, '%Y%m')
        ) AS month_number
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN customer_first_purchase fp
        ON c.customer_unique_id = fp.customer_unique_id
    WHERE o.order_status = 'delivered'
),
cohort_counts AS (
    SELECT
        cohort_month,
        month_number,
        COUNT(*) AS active_customers
    FROM customer_monthly_activity
    GROUP BY cohort_month, month_number
)
SELECT
    cohort_month,
    month_number,
    active_customers,
    ROUND(
        100 * active_customers /
        FIRST_VALUE(active_customers) OVER (
            PARTITION BY cohort_month
            ORDER BY month_number
        ), 2
    ) AS retention_pct
FROM cohort_counts
ORDER BY cohort_month, month_number;

-- Q5. Overall repeat purchase rate
SELECT COUNT(*)                                        AS total_customers,
       SUM(order_count > 1)                            AS repeat_customers,
       ROUND(100 * SUM(order_count > 1) / COUNT(*), 2) AS repeat_rate_pct
FROM (
    SELECT c.customer_unique_id,
           COUNT(DISTINCT o.order_id) AS order_count
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
) t;

-- FINDING: Only 3.00% of customers (2,801 of 93,358) placed more than one order, so the business depends almost entirely on acquiring new customers rather than retaining existing ones.

-- Q6. Order status and cancellation analysis
SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(
        100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2
    ) AS pct_of_orders,
    ROUND(
        100 * SUM(CASE WHEN order_status = 'canceled'
                       THEN COUNT(*) ELSE 0 END)
        OVER () / SUM(COUNT(*)) OVER (), 2
    ) AS cancellation_rate
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

-- Q7. Payment method analysis
SELECT
    p.payment_type,
    COUNT(DISTINCT p.order_id)                                  AS orders,
    ROUND(SUM(p.payment_value), 2)                              AS total_payment_value,
    ROUND(AVG(p.payment_value), 2)                              AS avg_payment_value,
    ROUND(AVG(p.payment_installments), 1)                       AS avg_installments,
    ROUND(100 * COUNT(DISTINCT p.order_id) /
          SUM(COUNT(DISTINCT p.order_id)) OVER (), 2)           AS pct_of_orders
FROM order_payments p
JOIN orders o ON p.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY p.payment_type
ORDER BY orders DESC;

-- Q8. RFM customer segmentation
DROP TABLE IF EXISTS rfm_customers;

CREATE TABLE rfm_customers AS
WITH customer_metrics AS (
    SELECT
        c.customer_unique_id,
        DATEDIFF(
            (SELECT MAX(order_purchase_timestamp)
             FROM orders
             WHERE order_status = 'delivered'),
            MAX(o.order_purchase_timestamp)
        ) AS recency_days,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(oi.price), 2) AS monetary
    FROM customers c
    JOIN orders o       ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
scored AS (
    SELECT
        *,
        NTILE(4) OVER (
            ORDER BY recency_days DESC
        ) AS r_score,
        CASE
            WHEN frequency >= 3 THEN 3
            WHEN frequency = 2 THEN 2
            ELSE 1
        END AS f_score,
        NTILE(4) OVER (
            ORDER BY monetary ASC
        ) AS m_score
    FROM customer_metrics
)
SELECT
    *,
    CASE
        WHEN f_score >= 2 AND r_score >= 3 THEN 'Champions'
        WHEN f_score >= 2 THEN 'Repeat - At Risk'
        WHEN r_score >= 3 AND m_score >= 3 THEN 'Recent Big Spenders'
        WHEN r_score >= 3 THEN 'Recent Low Spenders'
        WHEN m_score >= 3 THEN 'Lapsed Big Spenders'
        ELSE 'Lost'
    END AS segment
FROM scored;

-- Check customer distribution across segments
SELECT
    segment,
    COUNT(*) AS total_customers
FROM rfm_customers
GROUP BY segment
ORDER BY total_customers DESC;

-- Q9. Revenue by customer segment
SELECT
    segment,
    COUNT(*)                                                AS total_customers,
    ROUND(SUM(monetary), 2)                                 AS total_revenue,
    ROUND(AVG(monetary), 2)                                 AS avg_revenue_per_customer,
    ROUND(100 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 2) AS pct_of_revenue
FROM rfm_customers
GROUP BY segment
ORDER BY total_revenue DESC;

-- FINDING: Big spenders (Recent + Lapsed, ~47% of customers) generate ~78% of revenue, at ~R$232 per customer vs ~R$47 for low spenders. Repeat buyers are only 3% of customers (5.5% of revenue), so the biggest opportunity is converting recent big spenders (22,289 customers, 39% of revenue) into second-time buyers.

-- Q10. Seller performance and revenue contribution
WITH seller_revenue AS (
    SELECT
        oi.seller_id,
        COUNT(DISTINCT oi.order_id) AS total_orders,
        SUM(oi.price)               AS total_revenue
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.seller_id
)
SELECT
    seller_id,
    total_orders,
    ROUND(total_revenue, 2) AS total_revenue,
    RANK() OVER (ORDER BY total_revenue DESC) AS revenue_rank,
    ROUND(
        100 * total_revenue / SUM(total_revenue) OVER (), 2
    ) AS pct_of_total,
    ROUND(
        100 * SUM(total_revenue) OVER (
            ORDER BY total_revenue DESC
            ROWS UNBOUNDED PRECEDING
        ) / SUM(total_revenue) OVER (), 2
    ) AS cumulative_pct
FROM seller_revenue
ORDER BY revenue_rank
LIMIT 20;

-- Q11. Late delivery analysis
SELECT
    CASE
        WHEN order_delivered_customer_date > order_estimated_delivery_date
            THEN 'Late'
        ELSE 'On time'
    END AS delivery_status,
    COUNT(*) AS total_orders,
    ROUND(
        100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2
    ) AS pct_of_orders,
    ROUND(
        AVG(DATEDIFF(
            order_delivered_customer_date,
            order_estimated_delivery_date
        )), 1
    ) AS avg_days_vs_estimate
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
GROUP BY delivery_status;

-- Q12. Does delivery delay affect review scores?
SELECT
    CASE
        WHEN d.delay_days <= 0 THEN '1. On time or early'
        WHEN d.delay_days <= 3 THEN '2. 1-3 days late'
        WHEN d.delay_days <= 7 THEN '3. 4-7 days late'
        ELSE '4. 8+ days late'
    END AS delay_bucket,
    COUNT(*) AS total_reviews,
    ROUND(AVG(r.review_score), 2) AS avg_review_score
FROM (
    SELECT
        order_id,
        DATEDIFF(
            order_delivered_customer_date,
            order_estimated_delivery_date
        ) AS delay_days
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_estimated_delivery_date IS NOT NULL
) d
JOIN order_reviews r
    ON d.order_id = r.order_id
GROUP BY delay_bucket
ORDER BY delay_bucket;

-- FINDING: Delivery delay strongly lowers review scores: on-time orders average 4.29 stars, 1-3 days late 3.29, 4-7 days late 2.10, and 8+ days late 1.70. Late deliveries are only ~6.7% of reviews, so fixing a small share of orders would protect customer satisfaction.

-- Q13. Customer review score analysis
SELECT
    review_score,
    COUNT(*) AS total_reviews,
    ROUND(
        100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2
    ) AS pct_of_reviews
FROM order_reviews
GROUP BY review_score
ORDER BY review_score DESC;

-- FINDING: 77% of reviews are 4-5 stars, but 11.5% are 1-star, more than 2-star (3.2%) or 3-star (8.2%). Ratings are polarised. Late delivery (Q12) explains part of the low scores, but the remaining 1-star reviews likely come from other causes (e.g. product quality) that this data cannot show.

-- Q14. Revenue contribution by state
SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(oi.price), 2) AS total_revenue,
    ROUND(
        100 * SUM(oi.price) / SUM(SUM(oi.price)) OVER (), 2
    ) AS pct_of_revenue,
    RANK() OVER (
        ORDER BY SUM(oi.price) DESC
    ) AS revenue_rank
FROM orders o
JOIN customers c    ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY total_revenue DESC;

-- Q15. Month-over-month revenue growth
WITH monthly AS (
    SELECT
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS order_month,
        SUM(oi.price) AS revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY order_month
)
SELECT
    order_month,
    ROUND(revenue, 2) AS revenue,
    ROUND(
        LAG(revenue) OVER (ORDER BY order_month), 2
    ) AS prev_month_revenue,
    ROUND(
        100 * (
            revenue - LAG(revenue) OVER (ORDER BY order_month)
        ) / NULLIF(LAG(revenue) OVER (ORDER BY order_month), 0), 2
    ) AS mom_growth_pct
FROM monthly
ORDER BY order_month;