"""The classes that represent our data.

    Person (superclass)
        Customer
        Staff

    Product (superclass)
        PhysicalProduct
        DigitalProduct

    CreditCard, Order, OrderLine, Review (no inheritance needed)
"""

from src.models.people import Person, Customer, Staff
from src.models.catalog import Product, PhysicalProduct, DigitalProduct
from src.models.orders import CreditCard, Order, OrderLine, Review
