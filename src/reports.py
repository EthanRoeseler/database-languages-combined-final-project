from src import database


REPORTS = [
    {
        "title": "Customers and the products they bought over $100",
        "note": "Inner joins across four tables.",
        "sql": """
            SELECT c.first_name, c.last_name, p.name AS product,
                   pi.unit_price, pi.quantity
            FROM customer c
            INNER JOIN purchase pur ON pur.customer_id = c.customer_id
            INNER JOIN purchase_item pi ON pi.purchase_id = pur.purchase_id
            INNER JOIN product p ON p.product_id = pi.product_id
            WHERE pi.unit_price > 100
            ORDER BY pi.unit_price DESC
        """,
    },
    {
        "title": "Products with more than one review",
        "note": "GROUP BY with HAVING.",
        "sql": """
            SELECT p.name,
                   COUNT(r.review_id) AS number_of_reviews,
                   ROUND(AVG(r.rating), 2) AS average_rating
            FROM product p
            INNER JOIN review r ON r.product_id = p.product_id
            GROUP BY p.product_id, p.name
            HAVING COUNT(r.review_id) > 1
            ORDER BY average_rating DESC
        """,
    },
    {
        "title": "Every customer and how much they have spent",
        "note": "LEFT OUTER JOIN keeps customers who never ordered.",
        "sql": """
            SELECT c.first_name, c.last_name,
                   COUNT(DISTINCT pur.purchase_id) AS orders_placed,
                   COALESCE(SUM(pi.quantity * pi.unit_price), 0) AS total_spent
            FROM customer c
            LEFT OUTER JOIN purchase pur ON pur.customer_id = c.customer_id
            LEFT OUTER JOIN purchase_item pi ON pi.purchase_id = pur.purchase_id
            GROUP BY c.customer_id, c.first_name, c.last_name
            ORDER BY total_spent DESC
        """,
    },
    {
        "title": "Products priced above the average price",
        "note": "Uncorrelated subquery in the WHERE clause.",
        "sql": """
            SELECT name, category, price
            FROM product
            WHERE price > (SELECT AVG(price) FROM product)
            ORDER BY price DESC
        """,
    },
    {
        "title": "Products that have been reviewed but never bought",
        "note": "EXCEPT, which is set difference.",
        "sql": """
            SELECT p.name
            FROM product p INNER JOIN review r ON r.product_id = p.product_id
            EXCEPT
            SELECT p.name
            FROM product p INNER JOIN purchase_item pi ON pi.product_id = p.product_id
            ORDER BY name
        """,
    },
]


def run_report(report):
    """Run one report and return its rows."""
    return database.run_query(report["sql"])
