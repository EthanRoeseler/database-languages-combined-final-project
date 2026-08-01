# CampusMart - Design Document

**Ethan Roeseler**
CS4092 Database Design and Development / CS3003 Programming Languages
University of Cincinnati, Summer 2026

---

## 1. What the system does
- **Customers** browse and search the catalog, save credit cards, place orders with more than one product on them, look at their past orders, and review products
- **Staff** add products, change stock levels, and run reports. What a staff member is allowed to do depends on their job title (associate, manager, or admin)

PostgreSQL database with a Python menu program on top of it.
---

## 2. Requirements

### 2.1 Who uses it

| User | What they can do |
| --- | --- |
| Customer | Browse, save cards, order, review |
| Staff (Associate) | Add products, fix stock, see the low stock report |
| Staff (Manager) | Everything an associate can do, plus change prices and run reports |
| Staff (Admin) | Same as manager |
| Guest | Browse the catalog only |

### 2.2 What it has to do

**Catalog**
1. Store products with name, desc, category, price & stock count
2. Physical products have shipping/weight, differing from digital products
3. Staff can add products/change prices/change stock
4. Anyone can search the catalog

**Customers and cards**
6. Store a customer's name, email, phone, and city/state [Sample data]
7. Let a customer save more than one credit card
8. Store the last 4 of a card, not full card

**Orders**
9. Customer can order more than 1 product at a time in any quantity
10. Save the price for each rpoduct sold 
11. Ordered items go out of stock if no stock left
12. Not able to order out of stock items
13. Order Status

**Reviews**
14. Let a customer rate a product 1-5 with opt. comment
15. Only one review per customer per product

### 2.3 Rules the database enforces
- All SQL in the program uses placeholders (`%s`), so user input never gets pasted into a query string

### 2.4 Main use cases
**Placing an order.** The customer picks products and quantities, then picks a
saved card that has not expired. The program inserts the order, inserts each
line, and subtracts from stock. If any product turns out to be short, everything
gets rolled back and nothing is saved.

**Adding a product.** A staff member picks physical or digital. The program only
asks for the fields that kind of product needs (weight, or download size).

**Writing a review.** The customer picks a product and gives it 1 to 5 stars. If
they already reviewed it, the UNIQUE constraint rejects it.

---

### 3 Entities

| Entity | Attributes |
| --- | --- |
| CUSTOMER | customer_id (PK), first_name, last_name, email, phone, city, state |
| STAFF | staff_id (PK), first_name, last_name, email, job_title, hire_date |
| PRODUCT | product_id (PK), name, description, category, price, stock_quantity, product_type, weight_kg, download_mb |
| CREDIT_CARD | card_id (PK), cardholder_name, card_brand, last_four, exp_month, exp_year |
| PURCHASE | purchase_id (PK), purchase_date, status |
| REVIEW | review_id (PK), rating, comment |

### 3.1 Relationships, cardinality, and participation

| Relationship | Between | Cardinality | Participation |
| --- | --- | --- | --- |
| saves | CUSTOMER - CREDIT_CARD | 1:N | Card is total, customer is partial |
| places | CUSTOMER - PURCHASE | 1:N | Purchase is total, customer is partial |
| paid with | PURCHASE - CREDIT_CARD | N:1 | Purchase is partial |
| contains | PURCHASE - PRODUCT | **M:N** | Purchase is total |
| added by | STAFF - PRODUCT | 1:N | Product is partial |
| writes | CUSTOMER - REVIEW | 1:N | Review is total |
| is about | PRODUCT - REVIEW | 1:N | Review is total |

### 3.2 Turning the relationships into tables

- **1:N puts the foreign key on the N side.** A customer can save many cards but
  a card belongs to one customer, so `customer_id` goes in `credit_card`. Same
  reasoning puts `customer_id` in `purchase` and `added_by` in `product`.
- **M:N needs its own table.** An order holds many products and a product shows
  up on many orders, so `purchase_item` holds both primary keys. Together they
  make a composite primary key, which also stops the same product being added to
  one order twice.
- **Participation decides whether a foreign key can be NULL.** `purchase.card_id`
  is partial (an order does not have to keep pointing at a card forever) so it
  can be NULL. `purchase_item.purchase_id` is total, so it cannot.

`purchase_item` also holds `quantity` and `unit_price`, because those facts
belong to the pairing rather than to the order or the product on its own.

---

## 4. Relational schema

```
customer(customer_id [PK], first_name, last_name, email [UNIQUE], phone,
         city, state)

staff(staff_id [PK], first_name, last_name, email [UNIQUE], job_title, hire_date)
        job_title is ASSOCIATE, MANAGER, or ADMIN

product(product_id [PK], name, description, category, price, stock_quantity,
        product_type, weight_kg, download_mb, added_by [FK -> staff])
        product_type is PHYSICAL or DIGITAL
        CHECK: physical rows need weight_kg, digital rows need download_mb

credit_card(card_id [PK], customer_id [FK -> customer], cardholder_name,
            card_brand, last_four, exp_month, exp_year)

purchase(purchase_id [PK], customer_id [FK -> customer],
         card_id [FK -> credit_card], purchase_date, status)

purchase_item(purchase_id [CPK, FK -> purchase],
              product_id [CPK, FK -> product],
              quantity, unit_price)
        CPK = composite primary key

review(review_id [PK], customer_id [FK -> customer], product_id [FK -> product],
       rating, comment)
       UNIQUE(customer_id, product_id)
```

## 4. SQL

The database is PostgreSQL, started with `docker compose up -d`. The tables and
sample data are in `sql/schema_and_seed.sql`, loaded by `python -m src.setup_db`.
There are 4 staff, 7 customers, 12 products, 7 cards, 8 orders, 16 order lines,
and 11 reviews.

The five queries are in `sql/queries.sql` and the program runs the same SQL from
its Reports menu. The assignment asks for 3 with at least one multi-table query.

| # | Query | What it shows |
| --- | --- | --- |
| Q1 | Customers and products they bought over $100 | Inner join across four tables |
| Q2 | Products with more than one review | GROUP BY with HAVING |
| Q3 | Every customer and what they spent | LEFT OUTER JOIN keeps customers with no orders |
| Q4 | Products priced above average | Uncorrelated subquery |
| Q5 | Reviewed but never bought | EXCEPT (set difference) |

The catalog search in `src/store.py` also uses the LIKE wildcard operator.

Q1 and Q5 also have their relational algebra written above them in
`sql/queries.sql`. For example Q5 is:

```
π name (product ⋈ review)  -  π name (product ⋈ purchase_item)
```

---

## 5. Programming languages side (CS3003)

### 5.1 Why Python
- **No destructors.** In C++ we need to use destructors, but Python has garbage collection instead, so when nothing refers to an object any more it gets cleaned up on its own. 
  That is why `CreditCard` never needs to erase the card number itself: the full number is only ever a ocal variable, and once the method ends nothing points at it.
- **No method overloading.** C++ and Java can have two methods with the same name and different parameter lists, which is compile-time (static) polymorphism. 
  Python cannot do that, so where a Java version would overload a constructor, the Python version uses default parameter values instead.

### 5.2 The classes

```
Person                         Product
   Customer                       PhysicalProduct
   Staff                          DigitalProduct

CreditCard, Order, OrderLine, Review   (no inheritance needed)
```

**Inheritance.** `Person` holds what a customer and a staff member have in
common: an id, a name, and an email, plus `full_name()`. `Customer` and `Staff`
inherit all of that and add their own fields. Same idea for `Product`.

**Method overriding (runtime polymorphism).** `Person.role()` raises
`NotImplementedError`, because a plain "person" has no role. Both subclasses
override it. `Product.delivery_info()` works the same way, and the two versions
say different things:

```
Ships in 2-5 business days. Weight: 0.85 kg.
Instant download. Size: 4200 MB.
```
---

## 6. Testing the constraints
| What you try | What stops it |
| --- | --- |
| Order more than the stock | The UPDATE matches no rows, so we roll back |
| Review a product twice | UNIQUE (customer_id, product_id) |
| Rating of 0 or 6 | CHECK (rating BETWEEN 1 AND 5) |
| Negative price | CHECK, plus the property setter |
| Physical product with no weight | The product_type CHECK |

---