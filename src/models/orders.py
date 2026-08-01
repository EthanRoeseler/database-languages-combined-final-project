#A saved payment method
class CreditCard:
    def __init__(self, card_id, customer_id, cardholder_name, brand,
                 last_four, exp_month, exp_year):
        self.card_id = card_id
        self.customer_id = customer_id
        self.cardholder_name = cardholder_name
        self.brand = brand
        self.last_four = last_four
        self.exp_month = exp_month
        self.exp_year = exp_year

    def masked(self):
        return self.brand + " ****" + self.last_four

    def is_expired(self, today_year=2026, today_month=7):
        if self.exp_year < today_year:
            return True
        if self.exp_year == today_year and self.exp_month < today_month:
            return True
        return False

    def __str__(self):
        text = "[" + str(self.card_id) + "] " + self.masked()
        text = text + "  expires " + str(self.exp_month) + "/" + str(self.exp_year)
        if self.is_expired():
            text = text + "  (EXPIRED)"
        return text


#One product on an order, with the price it sold for that day
class OrderLine:
    def __init__(self, product_id, product_name, quantity, unit_price):
        self.product_id = product_id
        self.product_name = product_name
        self.quantity = quantity
        self.unit_price = unit_price

    def line_total(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return ("   " + str(self.quantity) + " x " + self.product_name.ljust(30)
                + ("$" + format(self.unit_price, ",.2f")).rjust(10)
                + ("$" + format(self.line_total(), ",.2f")).rjust(12))


#One purchase
#Holds a list of OrderLine objects
class Order:

    def __init__(self, order_id, customer_id, card_id=None, order_date=None,
                 status="PENDING"):
        self.order_id = order_id
        self.customer_id = customer_id
        self.card_id = card_id
        self.order_date = order_date
        self.status = status
        self.lines = []

    def add_line(self, new_line):
        # If this product is already on the order, just add to the quantity.
        for line in self.lines:
            if line.product_id == new_line.product_id:
                line.quantity = line.quantity + new_line.quantity
                return
        self.lines.append(new_line)

    def total(self):
        running_total = 0
        for line in self.lines:
            running_total = running_total + line.line_total()
        return running_total

    def __str__(self):
        if self.order_date is None:
            date_text = "not saved yet"
        else:
            date_text = str(self.order_date)[:10]
        return ("[" + str(self.order_id) + "] " + date_text + "  "
                + self.status.ljust(10)
                + ("$" + format(self.total(), ",.2f")).rjust(11)
                + "  (" + str(len(self.lines)) + " items)")


#A customers rating of a product, 1-5 stars
class Review:

    def __init__(self, review_id, customer_id, product_id, rating,
                 comment=None, customer_name=None):
        if rating < 1 or rating > 5:
            raise ValueError("Rating must be between 1 and 5.")
        self.review_id = review_id
        self.customer_id = customer_id
        self.product_id = product_id
        self.rating = rating
        self.comment = comment
        self.customer_name = customer_name

    def stars(self):
        return "*" * self.rating

    def __str__(self):
        who = self.customer_name if self.customer_name else "Customer " + str(self.customer_id)
        text = self.comment if self.comment else "(no comment)"
        return "   " + self.stars().ljust(6) + who + ": " + text
