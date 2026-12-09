-- =====================================================
-- 01_DATA_VALIDATION.SQL
-- E-COMMERCE DATA ANALYSIS PROJECT (Olist)
-- =====================================================
-- PURPOSE
-- Validate the loaded MySQL tables before analysis:
-- table list, row counts, missing values, duplicate keys,
-- and a closer look at repeated review IDs and geolocation rows.
-- =====================================================

-- 1. List all tables in the database
SHOW TABLES;

-- 2. Row count of each table
SELECT 'customers' AS table_name, COUNT(*) AS total_rows
FROM customers

UNION ALL
SELECT 'orders', COUNT(*) FROM orders

UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items

UNION ALL
SELECT 'order_payments', COUNT(*) FROM order_payments

UNION ALL
SELECT 'order_reviews', COUNT(*) FROM order_reviews

UNION ALL
SELECT 'products', COUNT(*) FROM products

UNION ALL
SELECT 'sellers', COUNT(*) FROM sellers

UNION ALL
SELECT 'geolocation', COUNT(*) FROM geolocation

UNION ALL
SELECT 'category_translation', COUNT(*) FROM category_translation;

-- 3. Missing values in key columns (combined count per table)
SELECT
    'customers' AS table_name,
    SUM(customer_id IS NULL) AS missing_values
FROM customers

UNION ALL
SELECT
    'orders',
    SUM(order_id IS NULL) +
    SUM(customer_id IS NULL) +
    SUM(order_status IS NULL) +
    SUM(order_purchase_timestamp IS NULL)
FROM orders

UNION ALL
SELECT
    'order_items',
    SUM(order_id IS NULL) +
    SUM(order_item_id IS NULL) +
    SUM(product_id IS NULL) +
    SUM(seller_id IS NULL)
FROM order_items

UNION ALL
SELECT
    'order_payments',
    SUM(order_id IS NULL) +
    SUM(payment_sequential IS NULL) +
    SUM(payment_type IS NULL)
FROM order_payments

UNION ALL
SELECT
    'order_reviews',
    SUM(review_id IS NULL) +
    SUM(order_id IS NULL)
FROM order_reviews

UNION ALL
SELECT
    'products',
    SUM(product_id IS NULL) +
    SUM(product_category_name IS NULL) +
    SUM(product_weight_g IS NULL)
FROM products

UNION ALL
SELECT
    'sellers',
    SUM(seller_id IS NULL)
FROM sellers

UNION ALL
SELECT
    'geolocation',
    SUM(geolocation_zip_code_prefix IS NULL) +
    SUM(geolocation_lat IS NULL) +
    SUM(geolocation_lng IS NULL)
FROM geolocation

UNION ALL
SELECT
    'category_translation',
    SUM(product_category_name IS NULL) +
    SUM(product_category_name_english IS NULL)
FROM category_translation;

-- 4. Duplicate records using primary / composite keys
SELECT
    'customers' AS table_name,
    COUNT(*) - COUNT(DISTINCT customer_id) AS duplicates
FROM customers

UNION ALL
SELECT
    'orders',
    COUNT(*) - COUNT(DISTINCT order_id)
FROM orders

UNION ALL
SELECT
    'order_items',
    COUNT(*) - COUNT(DISTINCT order_id, order_item_id)
FROM order_items

UNION ALL
SELECT
    'order_payments',
    COUNT(*) - COUNT(DISTINCT order_id, payment_sequential)
FROM order_payments

UNION ALL
SELECT
    'order_reviews',
    COUNT(*) - COUNT(DISTINCT review_id, order_id)
FROM order_reviews

UNION ALL
SELECT
    'products',
    COUNT(*) - COUNT(DISTINCT product_id)
FROM products

UNION ALL
SELECT
    'sellers',
    COUNT(*) - COUNT(DISTINCT seller_id)
FROM sellers

UNION ALL
SELECT
    'geolocation',
    COUNT(*) - COUNT(DISTINCT
        geolocation_zip_code_prefix,
        geolocation_lat,
        geolocation_lng)
FROM geolocation

UNION ALL
SELECT
    'category_translation',
    COUNT(*) - COUNT(DISTINCT product_category_name)
FROM category_translation;

-- =====================================================
-- INVESTIGATION: REPEATED REVIEW IDs
-- =====================================================

-- 5. Which review IDs appear more than once?
SELECT
    review_id,
    COUNT(*) AS occurrences
FROM order_reviews
GROUP BY review_id
HAVING COUNT(*) > 1
ORDER BY occurrences DESC
LIMIT 10;

-- 6. Do repeated review IDs belong to different orders?
SELECT
    review_id,
    COUNT(*) AS total_records,
    COUNT(DISTINCT order_id) AS different_orders
FROM order_reviews
GROUP BY review_id
HAVING COUNT(*) > 1
ORDER BY total_records DESC
LIMIT 10;

-- 7. Inspect a sample of repeated review IDs
SELECT
    review_id,
    order_id,
    review_score
FROM order_reviews
WHERE review_id IN (
    SELECT review_id
    FROM (
        SELECT review_id
        FROM order_reviews
        GROUP BY review_id
        HAVING COUNT(*) > 1
        LIMIT 5
    ) AS duplicates
)
ORDER BY review_id;

-- 8. Compare all review details for repeated review IDs
SELECT
    review_id,
    COUNT(*) AS total_records,
    COUNT(DISTINCT order_id) AS different_orders,
    COUNT(DISTINCT review_score) AS different_scores,
    COUNT(DISTINCT review_comment_title) AS different_titles,
    COUNT(DISTINCT review_comment_message) AS different_messages
FROM order_reviews
GROUP BY review_id
HAVING COUNT(*) > 1
ORDER BY total_records DESC
LIMIT 20;

-- 9. Inspect selected repeated review IDs in detail
SELECT
    review_id,
    order_id,
    review_score,
    review_comment_title,
    review_comment_message
FROM order_reviews
WHERE review_id IN (
    '08528f70f579f0c830189efc523d2182',
    '0c76e7a547a531e7bf9f0b99cba071c1',
    '1fb4ddc969e6bea80e38deec00393a6f'
)
ORDER BY review_id;

-- 10. Exact duplicates: same review_id AND order_id
SELECT
    review_id,
    order_id,
    COUNT(*) AS occurrences
FROM order_reviews
GROUP BY
    review_id,
    order_id
HAVING COUNT(*) > 1
ORDER BY occurrences DESC
LIMIT 10;

-- =====================================================
-- INVESTIGATION: GEOLOCATION TABLE
-- =====================================================

-- 11. Repeated zip code and coordinate combinations
SELECT
    geolocation_zip_code_prefix,
    geolocation_lat,
    geolocation_lng,
    COUNT(*) AS occurrences
FROM geolocation
GROUP BY
    geolocation_zip_code_prefix,
    geolocation_lat,
    geolocation_lng
HAVING COUNT(*) > 1
ORDER BY occurrences DESC
LIMIT 10;

-- 12. How many different coordinates exist per zip code?
SELECT
    geolocation_zip_code_prefix,
    COUNT(*) AS total_records,
    COUNT(DISTINCT CONCAT(
        geolocation_lat, '|', geolocation_lng
    )) AS different_coordinates
FROM geolocation
GROUP BY geolocation_zip_code_prefix
HAVING COUNT(*) > 1
ORDER BY total_records DESC
LIMIT 15;

-- 13. Total rows in geolocation
SELECT
    COUNT(*) AS total_rows
FROM geolocation;