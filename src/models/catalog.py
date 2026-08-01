"""
Classes for managing the product catalog.
Product [Superclass]
- PhysicalProduct [Subclass]
- DigitalProduct [Subclass]

Override the delivery_info() method in both subclasses, and override in_stock() in DigitalProduct

Price & Stock have getter/setters
"""


class Product:
    """Base class for anything sold in the store."""

    def __init__(self, product_id, name, category, price, stock, description=None):
        self.product_id = product_id
        self.name = name
        self.category = category
        self.description = description
        self._price = price
        self._stock = stock

    # --- price: getter and setter -----------------------------------------
    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, new_price):
        if new_price < 0:
            raise ValueError("Price cannot be negative.")
        self._price = new_price

    # --- stock: getter and setter -----------------------------------------
    @property
    def stock(self):
        return self._stock

    @stock.setter
    def stock(self, new_stock):
        if new_stock < 0:
            raise ValueError("Stock cannot be negative.")
        self._stock = new_stock

    # --- methods the subclasses change ------------------------------------
    def delivery_info(self):
        raise NotImplementedError("Subclasses must define delivery_info()")

    def in_stock(self, quantity=1):
        return self._stock >= quantity

    def __str__(self):
        return ("[" + str(self.product_id) + "] " + self.name.ljust(28)
                + self.category.ljust(12)
                + ("$" + format(self.price, ",.2f")).rjust(10))


class PhysicalProduct(Product):
    def __init__(self, product_id, name, category, price, stock,
                 weight_kg, description=None):
        super().__init__(product_id, name, category, price, stock, description)
        self.weight_kg = weight_kg

    def delivery_info(self):
        return "Ships in 2-5 business days. Weight: " + str(self.weight_kg) + " kg."


class DigitalProduct(Product):
    def __init__(self, product_id, name, category, price, stock,
                 download_mb, description=None):
        super().__init__(product_id, name, category, price, stock, description)
        self.download_mb = download_mb

    def delivery_info(self):
        return "Instant download. Size: " + str(self.download_mb) + " MB."

    def in_stock(self, quantity=1):
        return True
