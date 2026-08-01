DROP TABLE IF EXISTS review;
DROP TABLE IF EXISTS purchase_item;
DROP TABLE IF EXISTS purchase;
DROP TABLE IF EXISTS credit_card;
DROP TABLE IF EXISTS product;
DROP TABLE IF EXISTS staff;
DROP TABLE IF EXISTS customer;


-- ---------------------------------------------------------------------------
-- 1. customer
-- ---------------------------------------------------------------------------
CREATE TABLE customer (
    customer_id  SERIAL       PRIMARY KEY,
    first_name   VARCHAR(50)  NOT NULL,
    last_name    VARCHAR(50)  NOT NULL,
    email        VARCHAR(120) NOT NULL UNIQUE,
    phone        VARCHAR(20),
    city         VARCHAR(60),
    state        CHAR(2)
);


-- ---------------------------------------------------------------------------
-- 2. staff
-- ---------------------------------------------------------------------------
CREATE TABLE staff (
    staff_id    SERIAL       PRIMARY KEY,
    first_name  VARCHAR(50)  NOT NULL,
    last_name   VARCHAR(50)  NOT NULL,
    email       VARCHAR(120) NOT NULL UNIQUE,
    job_title   VARCHAR(20)  NOT NULL,
    hire_date   DATE         NOT NULL,
    CHECK (job_title IN ('ASSOCIATE', 'MANAGER', 'ADMIN'))
);


-- ---------------------------------------------------------------------------
-- 3. product
-- ---------------------------------------------------------------------------
CREATE TABLE product (
    product_id     SERIAL        PRIMARY KEY,
    name           VARCHAR(120)  NOT NULL,
    description    TEXT,
    category       VARCHAR(60)   NOT NULL,
    price          NUMERIC(10,2) NOT NULL,
    stock_quantity INTEGER       NOT NULL,
    product_type   VARCHAR(10)   NOT NULL,
    weight_kg      NUMERIC(6,2),
    download_mb    INTEGER,
    added_by       INTEGER       REFERENCES staff(staff_id),
    CHECK (price >= 0),
    CHECK (stock_quantity >= 0),
    CHECK (product_type IN ('PHYSICAL', 'DIGITAL')),
    CHECK (
        (product_type = 'PHYSICAL' AND weight_kg IS NOT NULL)
        OR
        (product_type = 'DIGITAL' AND download_mb IS NOT NULL)
    )
);


-- ---------------------------------------------------------------------------
-- 4. credit_card
-- ---------------------------------------------------------------------------
CREATE TABLE credit_card (
    card_id          SERIAL       PRIMARY KEY,
    customer_id      INTEGER      NOT NULL REFERENCES customer(customer_id),
    cardholder_name  VARCHAR(100) NOT NULL,
    card_brand       VARCHAR(20)  NOT NULL,
    last_four        CHAR(4)      NOT NULL,
    exp_month        INTEGER      NOT NULL,
    exp_year         INTEGER      NOT NULL,
    CHECK (card_brand IN ('VISA', 'MASTERCARD', 'AMEX', 'DISCOVER')),
    CHECK (exp_month BETWEEN 1 AND 12)
);


-- ---------------------------------------------------------------------------
-- 5. purchase
-- ---------------------------------------------------------------------------
CREATE TABLE purchase (
    purchase_id   SERIAL      PRIMARY KEY,
    customer_id   INTEGER     NOT NULL REFERENCES customer(customer_id),
    card_id       INTEGER     REFERENCES credit_card(card_id),
    purchase_date TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status        VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    CHECK (status IN ('PENDING', 'SHIPPED', 'DELIVERED', 'CANCELLED', 'RETURNED'))
);


-- ---------------------------------------------------------------------------
-- 6. purchase_item
-- ---------------------------------------------------------------------------
CREATE TABLE purchase_item (
    purchase_id INTEGER       NOT NULL REFERENCES purchase(purchase_id),
    product_id  INTEGER       NOT NULL REFERENCES product(product_id),
    quantity    INTEGER       NOT NULL,
    unit_price  NUMERIC(10,2) NOT NULL,
    PRIMARY KEY (purchase_id, product_id),
    CHECK (quantity > 0)
);


-- ---------------------------------------------------------------------------
-- 7. review
-- ---------------------------------------------------------------------------
CREATE TABLE review (
    review_id   SERIAL   PRIMARY KEY,
    customer_id INTEGER  NOT NULL REFERENCES customer(customer_id),
    product_id  INTEGER  NOT NULL REFERENCES product(product_id),
    rating      INTEGER  NOT NULL,
    comment     TEXT,
    CHECK (rating BETWEEN 1 AND 5),
    UNIQUE (customer_id, product_id)
);


-- ===========================================================================
-- SAMPLE DATA
-- ===========================================================================

INSERT INTO staff (first_name, last_name, email, job_title, hire_date) VALUES
    ('Dana',   'Whitfield', 'dana.whitfield@campusmart.com',  'MANAGER',   '2023-01-15'),
    ('Marcus', 'Ortega',    'marcus.ortega@campusmart.com',   'ASSOCIATE', '2024-03-02'),
    ('Priya',  'Raman',     'priya.raman@campusmart.com',     'ADMIN',     '2022-08-21'),
    ('Tobias', 'Lindqvist', 'tobias.lindqvist@campusmart.com','ASSOCIATE', '2025-05-19');

INSERT INTO customer (first_name, last_name, email, phone, city, state) VALUES
    ('Alina',   'Petrov',    'alina.petrov@example.com',    '513-555-0142', 'Cincinnati', 'OH'),
    ('Jamal',   'Okafor',    'jamal.okafor@example.com',    '513-555-0198', 'Cincinnati', 'OH'),
    ('Sofia',   'Marchetti', 'sofia.marchetti@example.com', '614-555-0177', 'Columbus',   'OH'),
    ('Wesley',  'Nakamura',  'wesley.nakamura@example.com', '859-555-0121', 'Covington',  'KY'),
    ('Harriet', 'Boone',     'harriet.boone@example.com',   '937-555-0163', 'Dayton',     'OH'),
    ('Noor',    'Al-Sayed',  'noor.alsayed@example.com',    '216-555-0189', 'Cleveland',  'OH'),
    ('Devon',   'Hartley',   'devon.hartley@example.com',   '740-555-0114', 'Athens',     'OH');

INSERT INTO product (name, description, category, price, stock_quantity,
                     product_type, weight_kg, download_mb, added_by) VALUES
    ('Mechanical Keyboard',    'Compact 87-key keyboard.',        'Electronics', 129.99,  40, 'PHYSICAL',  0.85, NULL, 1),
    ('Wireless Headset',       'Over-ear headset with mic.',      'Electronics', 249.50,  18, 'PHYSICAL',  0.31, NULL, 1),
    ('USB-C Docking Station',  '11-in-1 dock, dual monitors.',    'Electronics', 189.00,  12, 'PHYSICAL',  0.44, NULL, 2),
    ('Ergonomic Desk Chair',   'Mesh back with lumbar support.',  'Furniture',   319.95,   7, 'PHYSICAL', 14.20, NULL, 1),
    ('Standing Desk Riser',    'Adjustable 32-inch riser.',       'Furniture',   215.00,   9, 'PHYSICAL', 11.80, NULL, 4),
    ('Database Systems Book',  'Textbook on relational theory.',  'Books',        94.75,  55, 'PHYSICAL',  1.65, NULL, 2),
    ('Programming Lang Book',  'Textbook on paradigms.',          'Books',        62.40,  60, 'PHYSICAL',  0.90, NULL, 2),
    ('Insulated Water Bottle', 'Keeps drinks cold all day.',      'Lifestyle',    28.99, 120, 'PHYSICAL',  0.42, NULL, 4),
    ('Campus Hoodie',          'Cotton blend hoodie.',            'Apparel',      54.00,  75, 'PHYSICAL',  0.68, NULL, 4),
    ('SQL Video Course',       '12 hours of video lessons.',      'Digital',      79.99, 999, 'DIGITAL',   NULL, 4200, 3),
    ('E-Book Bundle',          'Six programming e-books.',        'Digital',      45.00, 999, 'DIGITAL',   NULL,  380, 3),
    ('Study Planner Template', 'Printable semester planner.',     'Digital',       9.99, 999, 'DIGITAL',   NULL,   12, 3);

INSERT INTO credit_card (customer_id, cardholder_name, card_brand,
                         last_four, exp_month, exp_year) VALUES
    (1, 'ALINA PETROV',    'VISA',        '4291',  6, 2028),
    (1, 'ALINA PETROV',    'AMEX',        '1007', 11, 2027),
    (2, 'JAMAL OKAFOR',    'MASTERCARD',  '8830',  2, 2029),
    (3, 'SOFIA MARCHETTI', 'VISA',        '5512',  9, 2027),
    (4, 'WESLEY NAKAMURA', 'DISCOVER',    '3344',  4, 2028),
    (5, 'HARRIET BOONE',   'VISA',        '7761',  1, 2030),
    (6, 'NOOR AL-SAYED',   'MASTERCARD',  '2205',  8, 2027);

INSERT INTO purchase (customer_id, card_id, purchase_date, status) VALUES
    (1, 1, '2026-06-24 10:12:00', 'DELIVERED'),
    (2, 3, '2026-06-27 15:48:00', 'DELIVERED'),
    (1, 2, '2026-07-02 09:05:00', 'SHIPPED'),
    (3, 4, '2026-07-06 13:31:00', 'DELIVERED'),
    (4, 5, '2026-07-11 17:22:00', 'PENDING'),
    (5, 6, '2026-07-15 11:59:00', 'DELIVERED'),
    (6, 7, '2026-07-19 08:40:00', 'RETURNED'),
    (2, 3, '2026-07-23 19:14:00', 'SHIPPED');

INSERT INTO purchase_item (purchase_id, product_id, quantity, unit_price) VALUES
    (1,  1, 1, 129.99),
    (1,  8, 2,  28.99),
    (2,  2, 1, 249.50),
    (2, 10, 1,  79.99),
    (3,  4, 1, 319.95),
    (3,  3, 1, 189.00),
    (4,  6, 1,  94.75),
    (4,  7, 1,  62.40),
    (5,  5, 1, 215.00),
    (5,  9, 2,  54.00),
    (6,  2, 1, 249.50),
    (6, 12, 1,   9.99),
    (7,  1, 1, 129.99),
    (8,  3, 1, 189.00),
    (8,  8, 1,  28.99),
    (8, 10, 1,  79.99);

INSERT INTO review (customer_id, product_id, rating, comment) VALUES
    (1,  1, 5, 'Typing feel is great.'),
    (1,  8, 4, 'Keeps ice all day, a bit heavy though.'),
    (2,  2, 5, 'Blocks out noise in the library.'),
    (2, 10, 3, 'Good content but slow in the middle.'),
    (3,  6, 4, 'Dense, but the join chapter is worth it.'),
    (3,  7, 5, 'Best explanation of type systems I have read.'),
    (3, 11, 4, 'Downloaded the sample, looks useful.'),
    (4,  5, 2, 'Wobbles when raised all the way up.'),
    (5,  2, 4, 'Comfortable, but the earcups get warm.'),
    (6,  1, 1, 'Arrived with two dead keys.'),
    (5, 12, 5, 'Simple and actually useful.');
