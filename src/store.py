#Main business logic overview

from src import database
from src.models import (Customer, Staff, Product, PhysicalProduct,
                        DigitalProduct, CreditCard, Order, OrderLine, Review)


# ---------------------------------------------------------------------------
# Turning database rows into objects
# ---------------------------------------------------------------------------

#Decides which subclass to use
def build_product(row):
    if row["product_type"] == "DIGITAL":
        return DigitalProduct(row["product_id"], row["name"], row["category"],
                              row["price"], row["stock_quantity"],
                              row["download_mb"], row["description"])
    return PhysicalProduct(row["product_id"], row["name"], row["category"],
                           row["price"], row["stock_quantity"],
                           row["weight_kg"], row["description"])

def build_customer(row):
    return Customer(row["customer_id"], row["first_name"], row["last_name"],
                    row["email"], row["phone"], row["city"], row["state"])


def build_staff(row):
    return Staff(row["staff_id"], row["first_name"], row["last_name"],
                 row["email"], row["job_title"])


def build_card(row):
    return CreditCard(row["card_id"], row["customer_id"], row["cardholder_name"],
                      row["card_brand"], row["last_four"],
                      row["exp_month"], row["exp_year"])


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------
def get_all_products():
    rows = database.run_query("SELECT * FROM product ORDER BY product_id")
    return [build_product(row) for row in rows]


def get_product(product_id):
    row = database.run_one("SELECT * FROM product WHERE product_id = %s",
                           (product_id,))
    if row is None:
        return None
    return build_product(row)


#Uses LIKE wildcard operator
def search_products_by_name(keyword):
    rows = database.run_query(
        "SELECT * FROM product WHERE name ILIKE %s ORDER BY name",
        ("%" + keyword + "%",))
    return [build_product(row) for row in rows]


def get_low_stock_products(limit=10):
    rows = database.run_query(
        """SELECT * FROM product
           WHERE product_type = 'PHYSICAL' AND stock_quantity <= %s
           ORDER BY stock_quantity""", (limit,))
    return [build_product(row) for row in rows]


#Insert a new product
def add_product(product, staff_id):
    if isinstance(product, DigitalProduct):
        product_type = "DIGITAL"
        weight = None
        download = product.download_mb
    else:
        product_type = "PHYSICAL"
        weight = product.weight_kg
        download = None

    row = database.run_insert(
        """INSERT INTO product (name, description, category, price,
                                stock_quantity, product_type, weight_kg,
                                download_mb, added_by)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
           RETURNING product_id""",
        (product.name, product.description, product.category, product.price,
         product.stock, product_type, weight, download, staff_id))
    return row["product_id"]


def update_price(product_id, new_price):
    return database.run_command(
        "UPDATE product SET price = %s WHERE product_id = %s",
        (new_price, product_id))


#Add to or subtract from the stock of a product
def change_stock(product_id, amount):
    return database.run_command(
        """UPDATE product SET stock_quantity = stock_quantity + %s
           WHERE product_id = %s AND stock_quantity + %s >= 0""",
        (amount, product_id, amount))


# ---------------------------------------------------------------------------
# Customers and staff
# ---------------------------------------------------------------------------
def get_all_customers():
    rows = database.run_query("SELECT * FROM customer ORDER BY customer_id")
    return [build_customer(row) for row in rows]


def get_all_staff():
    rows = database.run_query("SELECT * FROM staff ORDER BY staff_id")
    return [build_staff(row) for row in rows]


# ---------------------------------------------------------------------------
# Credit cards
# ---------------------------------------------------------------------------
def get_cards_for_customer(customer_id):
    rows = database.run_query(
        "SELECT * FROM credit_card WHERE customer_id = %s ORDER BY card_id",
        (customer_id,))
    return [build_card(row) for row in rows]


def add_card(card):
    row = database.run_insert(
        """INSERT INTO credit_card (customer_id, cardholder_name, card_brand,
                                    last_four, exp_month, exp_year)
           VALUES (%s, %s, %s, %s, %s, %s) RETURNING card_id""",
        (card.customer_id, card.cardholder_name, card.brand, card.last_four,
         card.exp_month, card.exp_year))
    return row["card_id"]


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

#Save an order and take the # of items out of stock
def place_order(order):
    conn = database.connect()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO purchase (customer_id, card_id, status)
               VALUES (%s, %s, %s) RETURNING purchase_id""",
            (order.customer_id, order.card_id, order.status))
        order_id = cursor.fetchone()["purchase_id"]

        for line in order.lines:
            cursor.execute(
                """INSERT INTO purchase_item (purchase_id, product_id,
                                              quantity, unit_price)
                   VALUES (%s, %s, %s, %s)""",
                (order_id, line.product_id, line.quantity, line.unit_price))

            # Digital products are not counted, so this only changes physical ones.
            cursor.execute(
                """UPDATE product SET stock_quantity = stock_quantity - %s
                   WHERE product_id = %s AND product_type = 'PHYSICAL'
                     AND stock_quantity >= %s""",
                (line.quantity, line.product_id, line.quantity))

            if cursor.rowcount == 0:
                product = get_product(line.product_id)
                if isinstance(product, PhysicalProduct):
                    raise ValueError("Not enough stock for " + product.name
                                     + " (asked for " + str(line.quantity)
                                     + ", only " + str(product.stock) + " left)")
        conn.commit()
        cursor.close()
        return order_id
    except Exception:
        conn.rollback()
        cursor.close()
        raise


def get_orders_for_customer(customer_id):
    rows = database.run_query(
        """SELECT * FROM purchase WHERE customer_id = %s
           ORDER BY purchase_date DESC""", (customer_id,))
    orders = []
    for row in rows:
        order = Order(row["purchase_id"], row["customer_id"], row["card_id"],
                      row["purchase_date"], row["status"])
        for line in get_order_lines(order.order_id):
            order.add_line(line)
        orders.append(order)
    return orders


def get_order_lines(order_id):
    rows = database.run_query(
        """SELECT pi.product_id, pi.quantity, pi.unit_price, p.name
           FROM purchase_item pi
           INNER JOIN product p ON p.product_id = pi.product_id
           WHERE pi.purchase_id = %s
           ORDER BY p.name""", (order_id,))
    return [OrderLine(row["product_id"], row["name"], row["quantity"],
                      row["unit_price"]) for row in rows]


# ---------------------------------------------------------------------------
# Reviews
# ---------------------------------------------------------------------------
def get_reviews_for_product(product_id):
    rows = database.run_query(
        """SELECT r.review_id, r.customer_id, r.product_id, r.rating, r.comment,
                  c.first_name, c.last_name
           FROM review r
           INNER JOIN customer c ON c.customer_id = r.customer_id
           WHERE r.product_id = %s
           ORDER BY r.review_id""", (product_id,))
    reviews = []
    for row in rows:
        name = row["first_name"] + " " + row["last_name"]
        reviews.append(Review(row["review_id"], row["customer_id"],
                              row["product_id"], row["rating"],
                              row["comment"], name))
    return reviews


def get_average_rating(product_id):
    row = database.run_one(
        "SELECT AVG(rating) AS average FROM review WHERE product_id = %s",
        (product_id,))
    return row["average"]


def add_review(review):
    row = database.run_insert(
        """INSERT INTO review (customer_id, product_id, rating, comment)
           VALUES (%s, %s, %s, %s) RETURNING review_id""",
        (review.customer_id, review.product_id, review.rating, review.comment))
    return row["review_id"]
