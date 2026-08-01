-- ---------------------------------------------------------------------------
-- Q1. Customers and the products they bought for more than $100.
--     Joins four tables.
--
-- Relational algebra:
--   π first_name, last_name, name, unit_price, quantity
--     ( σ unit_price > 100
--        ( customer ⋈ purchase ⋈ purchase_item ⋈ product ) )
-- ---------------------------------------------------------------------------
SELECT c.first_name, c.last_name, p.name AS product,
       pi.unit_price, pi.quantity
FROM customer c
INNER JOIN purchase pur ON pur.customer_id = c.customer_id
INNER JOIN purchase_item pi ON pi.purchase_id = pur.purchase_id
INNER JOIN product p ON p.product_id = pi.product_id
WHERE pi.unit_price > 100
ORDER BY pi.unit_price DESC;


-- ---------------------------------------------------------------------------
-- Q2. Products with more than one review.
--     WHERE filters rows before grouping, HAVING filters the groups after.
-- ---------------------------------------------------------------------------
SELECT p.name,
       COUNT(r.review_id) AS number_of_reviews,
       ROUND(AVG(r.rating), 2) AS average_rating
FROM product p
INNER JOIN review r ON r.product_id = p.product_id
GROUP BY p.product_id, p.name
HAVING COUNT(r.review_id) > 1
ORDER BY average_rating DESC;


-- ---------------------------------------------------------------------------
-- Q3. Every customer and how much they have spent.
--     LEFT OUTER JOIN so customers with no orders still show up with 0,
--     instead of disappearing the way an inner join would drop them.
-- ---------------------------------------------------------------------------
SELECT c.first_name, c.last_name,
       COUNT(DISTINCT pur.purchase_id) AS orders_placed,
       COALESCE(SUM(pi.quantity * pi.unit_price), 0) AS total_spent
FROM customer c
LEFT OUTER JOIN purchase pur ON pur.customer_id = c.customer_id
LEFT OUTER JOIN purchase_item pi ON pi.purchase_id = pur.purchase_id
GROUP BY c.customer_id, c.first_name, c.last_name
ORDER BY total_spent DESC;


-- ---------------------------------------------------------------------------
-- Q4. Products that cost more than the average product.
--     The subquery runs once on its own, so it is an uncorrelated subquery.
-- ---------------------------------------------------------------------------
SELECT name, category, price
FROM product
WHERE price > (SELECT AVG(price) FROM product)
ORDER BY price DESC;


-- ---------------------------------------------------------------------------
-- Q5. Products that have been reviewed but never bought.
--     EXCEPT is set difference: everything in the first result that is not
--     in the second.
--
-- Relational algebra:
--   π name (product ⋈ review)  -  π name (product ⋈ purchase_item)
-- ---------------------------------------------------------------------------
SELECT p.name
FROM product p INNER JOIN review r ON r.product_id = p.product_id
EXCEPT
SELECT p.name
FROM product p INNER JOIN purchase_item pi ON pi.product_id = p.product_id
ORDER BY name;
