
from decimal import Decimal

from sqlalchemy import text
from src.database import engine


# ---------------- Common database helper ----------------

def _clean(value):
    """Convert Decimal values into floats for JSON/Gemini compatibility."""
    return float(value) if isinstance(value, Decimal) else value


def _run(sql):
    """Execute a read-only SQL query and return results as plain dictionaries."""
    with engine.connect() as connection:
        result = connection.execute(text(sql))

        return [
            {key: _clean(value) for key, value in row._mapping.items()}
            for row in result
        ]


def _validate_limit(limit):
    """Restrict result limits to a safe range."""
    return max(1, min(int(limit), 50))


# ==========================================================
# 1. BUSINESS OVERVIEW
# ==========================================================

def get_total_orders() -> dict:
    """Total number of delivered orders."""
    return _run("""
        SELECT COUNT(DISTINCT order_id) AS total_orders
        FROM orders
        WHERE order_status = 'delivered'
    """)[0]


def get_total_revenue() -> dict:
    """Total product revenue in Brazilian reais (R$), delivered orders only, excluding freight."""
    return _run("""
        SELECT ROUND(SUM(oi.price), 2) AS total_revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.order_status = 'delivered'
    """)[0]


def get_average_order_value() -> dict:
    """Average product revenue per delivered order in R$."""
    return _run("""
        SELECT ROUND(
            SUM(oi.price) / COUNT(DISTINCT o.order_id), 2
        ) AS average_order_value
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
    """)[0]


def get_order_status_summary() -> list:
    """Number of orders for each order status."""
    return _run("""
        SELECT
            order_status,
            COUNT(*) AS total_orders
        FROM orders
        GROUP BY order_status
        ORDER BY total_orders DESC
    """)


def get_cancellation_rate() -> dict:
    """Cancellation rate among all orders, with canceled and unavailable order counts."""
    return _run("""
        SELECT
            COUNT(*) AS total_orders,
            SUM(order_status = 'canceled') AS canceled_orders,
            ROUND(
                100.0 * SUM(order_status = 'canceled') / COUNT(*), 2
            ) AS cancellation_rate_pct,
            SUM(order_status = 'unavailable') AS unavailable_orders
        FROM orders
    """)[0]


# ==========================================================
# 2. REVENUE AND BUSINESS TRENDS
# ==========================================================

def get_monthly_revenue() -> list:
    """Monthly product revenue in R$, for delivered orders."""
    return _run("""
        SELECT
            DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
            ROUND(SUM(oi.price), 2) AS monthly_revenue
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY month
        ORDER BY month
    """)


def get_monthly_revenue_growth() -> list:
    """Monthly revenue and month-over-month growth percentage."""
    return _run("""
        WITH monthly AS (
            SELECT
                DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
                SUM(oi.price) AS revenue
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            WHERE o.order_status = 'delivered'
            GROUP BY month
        )
        SELECT
            month,
            ROUND(revenue, 2) AS revenue,
            ROUND(
                100.0 * (
                    revenue - LAG(revenue) OVER (ORDER BY month)
                ) / NULLIF(
                    LAG(revenue) OVER (ORDER BY month), 0
                ), 2
            ) AS mom_growth_pct
        FROM monthly
        ORDER BY month
    """)


def get_top_categories(limit: int = 10) -> list:
    """Top product categories by revenue in R$, using English category names."""
    limit = _validate_limit(limit)

    return _run(f"""
        SELECT
            t.product_category_name_english AS category,
            ROUND(SUM(oi.price), 2) AS revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN products p ON oi.product_id = p.product_id
        JOIN category_translation t
            ON p.product_category_name = t.product_category_name
        WHERE o.order_status = 'delivered'
        GROUP BY t.product_category_name_english
        ORDER BY revenue DESC
        LIMIT {limit}
    """)


def get_revenue_by_state() -> list:
    """Revenue and delivered order count for each Brazilian state."""
    return _run("""
        SELECT
            c.customer_state AS state,
            COUNT(DISTINCT o.order_id) AS total_orders,
            ROUND(SUM(oi.price), 2) AS revenue
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY c.customer_state
        ORDER BY revenue DESC
    """)


def get_top_sellers(limit: int = 10) -> list:
    """Top sellers by delivered product revenue, with order counts and revenue share."""
    limit = _validate_limit(limit)

    return _run(f"""
        SELECT
            oi.seller_id,
            COUNT(DISTINCT oi.order_id) AS orders,
            ROUND(SUM(oi.price), 2) AS revenue,
            ROUND(
                100.0 * SUM(oi.price)
                / SUM(SUM(oi.price)) OVER (), 2
            ) AS pct_of_total_revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY oi.seller_id
        ORDER BY revenue DESC
        LIMIT {limit}
    """)


# ==========================================================
# 3. CUSTOMER ANALYSIS
# ==========================================================

def get_top_customers() -> list:
    """Top 10 customers by delivered-order spending, using unique customer IDs."""
    return _run("""
        SELECT
            c.customer_unique_id,
            ROUND(SUM(oi.price), 2) AS total_spending
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY c.customer_unique_id
        ORDER BY total_spending DESC
        LIMIT 10
    """)


def get_repeat_purchase_rate() -> dict:
    """Percentage of customers with more than one purchase, based on the RFM table."""
    return _run("""
        SELECT
            COUNT(*) AS total_customers,
            SUM(frequency > 1) AS repeat_customers,
            ROUND(
                100.0 * SUM(frequency > 1) / COUNT(*), 2
            ) AS repeat_rate_pct
        FROM rfm_customers
    """)[0]


def get_revenue_by_customer_segment() -> list:
    """Customer count, revenue and revenue share for each RFM segment."""
    return _run("""
        SELECT
            segment,
            COUNT(*) AS customers,
            ROUND(SUM(monetary), 2) AS revenue,
            ROUND(
                100.0 * SUM(monetary)
                / SUM(SUM(monetary)) OVER (), 2
            ) AS pct_of_revenue
        FROM rfm_customers
        GROUP BY segment
        ORDER BY revenue DESC
    """)


# ==========================================================
# 4. DELIVERY ANALYSIS
# ==========================================================

def get_average_delivery_time() -> dict:
    """Average delivery time in days for delivered orders."""
    return _run("""
        SELECT
            ROUND(
                AVG(
                    DATEDIFF(
                        order_delivered_customer_date,
                        order_purchase_timestamp
                    )
                ), 1
            ) AS avg_delivery_days
        FROM orders
        WHERE order_status = 'delivered'
          AND order_delivered_customer_date IS NOT NULL
    """)[0]


def get_late_delivery_rate() -> dict:
    """Late delivery percentage and average days late."""
    return _run("""
        SELECT
            COUNT(*) AS delivered_orders,

            SUM(
                order_delivered_customer_date >
                order_estimated_delivery_date
            ) AS late_orders,

            ROUND(
                100.0 * SUM(
                    order_delivered_customer_date >
                    order_estimated_delivery_date
                ) / COUNT(*), 2
            ) AS late_rate_pct,

            ROUND(
                AVG(
                    CASE
                        WHEN order_delivered_customer_date >
                             order_estimated_delivery_date
                        THEN DATEDIFF(
                            order_delivered_customer_date,
                            order_estimated_delivery_date
                        )
                    END
                ), 1
            ) AS avg_days_late

        FROM orders
        WHERE order_status = 'delivered'
          AND order_delivered_customer_date IS NOT NULL
          AND order_estimated_delivery_date IS NOT NULL
    """)[0]


def get_average_freight_cost() -> dict:
    """Average freight cost per item and freight as a percentage of product revenue."""
    return _run("""
        SELECT
            ROUND(AVG(oi.freight_value), 2) AS avg_freight_per_item,
            ROUND(
                100.0 * SUM(oi.freight_value) / SUM(oi.price), 2
            ) AS freight_pct_of_revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.order_status = 'delivered'
    """)[0]


# ==========================================================
# 5. PAYMENT ANALYSIS
# ==========================================================

def get_payment_method_summary() -> list:
    """Payment value, distinct orders and average installments per payment record."""
    return _run("""
        SELECT
            p.payment_type,
            COUNT(DISTINCT p.order_id) AS orders,
            ROUND(SUM(p.payment_value), 2) AS total_payment_value,
            ROUND(AVG(p.payment_installments), 1) AS avg_installments
        FROM order_payments p
        JOIN orders o ON p.order_id = o.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY p.payment_type
        ORDER BY orders DESC
    """)


# ==========================================================
# 6. CUSTOMER REVIEW ANALYSIS
# ==========================================================

def get_review_summary() -> list:
    """Number and percentage of reviews for each review score."""
    return _run("""
        SELECT
            review_score,
            COUNT(*) AS total_reviews,
            ROUND(
                100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2
            ) AS pct_of_reviews
        FROM order_reviews
        GROUP BY review_score
        ORDER BY review_score DESC
    """)


def get_review_score_by_delivery_delay() -> list:
    """Average review score for different delivery delay groups."""
    return _run("""
        SELECT
            CASE
                WHEN d.delay_days <= 0
                    THEN '1. On time or early'
                WHEN d.delay_days <= 3
                    THEN '2. 1-3 days late'
                WHEN d.delay_days <= 7
                    THEN '3. 4-7 days late'
                ELSE '4. 8+ days late'
            END AS delay_bucket,

            COUNT(*) AS reviews,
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

        JOIN order_reviews r ON d.order_id = r.order_id

        GROUP BY delay_bucket
        ORDER BY delay_bucket
    """)


def get_category_review_scores() -> list:
    """Average review score by product category, with at least 100 reviews."""
    return _run("""
        SELECT
            category,
            COUNT(*) AS reviews,
            ROUND(AVG(review_score), 2) AS avg_review_score
        FROM (
            SELECT DISTINCT
                r.review_id,
                r.order_id,
                r.review_score,
                t.product_category_name_english AS category
            FROM order_reviews r
            JOIN orders o ON r.order_id = o.order_id
            JOIN order_items oi ON o.order_id = oi.order_id
            JOIN products p ON oi.product_id = p.product_id
            JOIN category_translation t
                ON p.product_category_name = t.product_category_name
            WHERE o.order_status = 'delivered'
        ) x
        GROUP BY category
        HAVING COUNT(*) >= 100
        ORDER BY avg_review_score ASC
    """)


# ==========================================================
# 7. TEST ALL 20 FUNCTIONS
# ==========================================================

if __name__ == "__main__":

    tests = [
        ("01. Total Orders", get_total_orders),
        ("02. Total Revenue", get_total_revenue),
        ("03. Average Order Value", get_average_order_value),
        ("04. Order Status Summary", get_order_status_summary),
        ("05. Cancellation Rate", get_cancellation_rate),
        ("06. Monthly Revenue", get_monthly_revenue),
        ("07. Monthly Revenue Growth", get_monthly_revenue_growth),
        ("08. Top Categories", get_top_categories),
        ("09. Revenue by State", get_revenue_by_state),
        ("10. Top Sellers", get_top_sellers),
        ("11. Top Customers", get_top_customers),
        ("12. Repeat Purchase Rate", get_repeat_purchase_rate),
        ("13. Revenue by Customer Segment", get_revenue_by_customer_segment),
        ("14. Average Delivery Time", get_average_delivery_time),
        ("15. Late Delivery Rate", get_late_delivery_rate),
        ("16. Average Freight Cost", get_average_freight_cost),
        ("17. Payment Method Summary", get_payment_method_summary),
        ("18. Review Summary", get_review_summary),
        ("19. Review Score by Delivery Delay", get_review_score_by_delivery_delay),
        ("20. Category Review Scores", get_category_review_scores),
    ]

    passed = 0
    failed = 0

    for name, function in tests:
        print(f"\n--- {name} ---")

        try:
            result = function()
            print(result)
            passed += 1

        except Exception as error:
            print(f"ERROR: {error}")
            failed += 1

    print("\n" + "=" * 45)
    print(f"TEST RESULTS: {passed} PASSED | {failed} FAILED")
    print("=" * 45)
