from src import database, store, reports, ui
from src.models import PhysicalProduct, DigitalProduct
from src.models import CreditCard, Order, OrderLine, Review

CARD_BRANDS = ["VISA", "MASTERCARD", "AMEX", "DISCOVER"]


# ---------------------------------------------------------------------------
# Catalog (customers and staff both use this)
# ---------------------------------------------------------------------------
def catalog_menu():
    while True:
        ui.heading("Catalog")
        choice = ui.ask_menu([
            ("1", "Show all products"),
            ("2", "Search by name"),
            ("3", "Product details and reviews"),
            ("0", "Back"),
        ])

        if choice == "0":
            return
        elif choice == "1":
            ui.show_list(store.get_all_products())
        elif choice == "2":
            keyword = ui.ask("Search for")
            ui.show_list(store.search_products_by_name(keyword))
        elif choice == "3":
            product = ui.ask_choice("Pick a product", store.get_all_products())
            if product is not None:
                show_product_details(product)
        ui.pause()


def show_product_details(product):
    ui.heading(product.name)
    ui.show("Category: " + product.category)
    ui.show("Price:    $" + format(product.price, ",.2f"))
    # The same line works for both kinds of product, because each subclass
    # has its own version of delivery_info().
    ui.show("Delivery: " + product.delivery_info())
    if product.in_stock():
        ui.show("In stock: yes")
    else:
        ui.show("In stock: no")
    if product.description is not None:
        ui.show("About:    " + product.description)

    average = store.get_average_rating(product.product_id)
    reviews = store.get_reviews_for_product(product.product_id)
    print()
    if average is None:
        ui.show("No reviews yet.")
    else:
        ui.show("Average rating: " + format(average, ".1f") + " out of 5")
        for review in reviews:
            print(str(review))


# ---------------------------------------------------------------------------
# Customer menu
# ---------------------------------------------------------------------------
def customer_menu(customer):
    while True:
        ui.heading("Customer menu - " + customer.full_name())
        choice = ui.ask_menu([
            ("1", "Browse the catalog"),
            ("2", "My credit cards"),
            ("3", "Add a credit card"),
            ("4", "Place an order"),
            ("5", "My past orders"),
            ("6", "Write a review"),
            ("0", "Sign out"),
        ])

        if choice == "0":
            return
        elif choice == "1":
            catalog_menu()
            continue
        elif choice == "2":
            ui.show_list(store.get_cards_for_customer(customer.person_id))
        elif choice == "3":
            add_card(customer)
        elif choice == "4":
            place_order(customer)
        elif choice == "5":
            show_order_history(customer)
        elif choice == "6":
            write_review(customer)
        ui.pause()


def add_card(customer):
    ui.heading("Add a credit card")
    ui.show("We only save the brand and the last four digits.")
    name = ui.ask("Name on card", customer.full_name())
    brand = ui.ask_choice("Card brand", CARD_BRANDS)
    if brand is None:
        return
    last_four = ui.ask("Last four digits")
    if len(last_four) != 4 or not last_four.isdigit():
        ui.show("That is not four digits. Card not saved.")
        return
    month = ui.ask_int("Expiration month (1-12)", 1, 12)
    year = ui.ask_int("Expiration year", 2026, 2050)

    card = CreditCard(None, customer.person_id, name, brand, last_four, month, year)
    new_id = store.add_card(card)
    ui.show("Saved card #" + str(new_id) + ": " + card.masked())


def place_order(customer):
    ui.heading("Place an order")

    cards = store.get_cards_for_customer(customer.person_id)
    usable_cards = [card for card in cards if not card.is_expired()]
    if len(usable_cards) == 0:
        ui.show("You need a card on file first. Use option 3.")
        return

    order = Order(None, customer.person_id)
    while True:
        product = ui.ask_choice("Pick a product to add", store.get_all_products())
        if product is None:
            break
        quantity = ui.ask_int("How many", 1)
        if not product.in_stock(quantity):
            ui.show("Sorry, only " + str(product.stock) + " left. Not added.")
        else:
            order.add_line(OrderLine(product.product_id, product.name,
                                     quantity, product.price))
            ui.show("Added " + str(quantity) + " x " + product.name)
        if not ui.ask_yes_no("Add another product?"):
            break

    if len(order.lines) == 0:
        ui.show("Nothing in the cart, order cancelled.")
        return

    ui.heading("Your order")
    for line in order.lines:
        print(str(line))
    ui.show("TOTAL: $" + format(order.total(), ",.2f"))

    print()
    card = ui.ask_choice("Pay with which card", usable_cards)
    if card is None:
        ui.show("Order cancelled.")
        return
    order.card_id = card.card_id

    if not ui.ask_yes_no("Place this order?"):
        ui.show("Order cancelled.")
        return

    try:
        new_id = store.place_order(order)
        ui.show("Order #" + str(new_id) + " placed. Total $"
                + format(order.total(), ",.2f"))
    except ValueError as problem:
        ui.show("Could not place the order: " + str(problem))
        ui.show("Nothing was saved.")


def show_order_history(customer):
    ui.heading("Orders for " + customer.full_name())
    orders = store.get_orders_for_customer(customer.person_id)
    if len(orders) == 0:
        ui.show("No orders yet.")
        return
    for order in orders:
        print("  " + str(order))
        for line in order.lines:
            print(str(line))
        print()


def write_review(customer):
    ui.heading("Write a review")
    product = ui.ask_choice("Which product", store.get_all_products())
    if product is None:
        return
    rating = ui.ask_int("Rating (1 to 5)", 1, 5)
    comment = ui.ask_optional("Comment")
    review = Review(None, customer.person_id, product.product_id, rating, comment)
    try:
        new_id = store.add_review(review)
        ui.show("Saved review #" + str(new_id) + " " + review.stars())
    except Exception:
        database.connection.rollback()
        ui.show("You have already reviewed this product.")


# ---------------------------------------------------------------------------
# Staff menu
# ---------------------------------------------------------------------------
def staff_menu(staff):
    while True:
        ui.heading("Staff menu - " + staff.full_name() + " (" + staff.job_title.title() + ")")

        # Build the menu out of what this person is allowed to do.
        options = [("1", "Browse the catalog")]
        if staff.can_manage_catalog():
            options.append(("2", "Add a product"))
            options.append(("3", "Change stock levels"))
            options.append(("4", "Low stock report"))
        if staff.can_change_prices():
            options.append(("5", "Change a price"))
        if staff.can_view_reports():
            options.append(("6", "Run reports"))
        options.append(("0", "Sign out"))

        choice = ui.ask_menu(options)

        if choice == "0":
            return
        elif choice == "1":
            catalog_menu()
            continue
        elif choice == "2":
            add_new_product(staff)
        elif choice == "3":
            change_stock()
        elif choice == "4":
            ui.heading("Products with 10 or fewer left")
            ui.show_list(store.get_low_stock_products(10))
        elif choice == "5":
            change_price()
        elif choice == "6":
            reports_menu()
            continue
        ui.pause()


def add_new_product(staff):
    ui.heading("Add a product")
    kind = ui.ask_menu([("1", "Physical product (gets shipped)"),
                        ("2", "Digital product (gets downloaded)")])
    name = ui.ask("Product name")
    category = ui.ask("Category")
    description = ui.ask_optional("Description")
    price = ui.ask_money("Price")

    if kind == "1":
        stock = ui.ask_int("How many in stock", 0)
        weight = ui.ask_money("Weight in kg")
        product = PhysicalProduct(None, name, category, price, stock,
                                  weight, description)
    else:
        size = ui.ask_int("Download size in MB", 0)
        product = DigitalProduct(None, name, category, price, 999,
                                 size, description)

    new_id = store.add_product(product, staff.person_id)
    ui.show("Added product #" + str(new_id) + ": " + product.name)
    ui.show(product.delivery_info())


def change_price():
    product = ui.ask_choice("Which product", store.get_all_products())
    if product is None:
        return
    ui.show("Current price: $" + format(product.price, ",.2f"))
    new_price = ui.ask_money("New price")
    try:
        # The property setter checks the value before we save it.
        product.price = new_price
    except ValueError as problem:
        ui.show(str(problem))
        return
    store.update_price(product.product_id, new_price)
    ui.show(product.name + " is now $" + format(new_price, ",.2f"))


def change_stock():
    product = ui.ask_choice("Which product", store.get_all_products())
    if product is None:
        return
    ui.show("Current stock: " + str(product.stock))
    amount = ui.ask_int("Change by how much (use a negative number to remove)")
    changed = store.change_stock(product.product_id, amount)
    if changed == 0:
        ui.show("That would put the stock below zero, so nothing changed.")
    else:
        updated = store.get_product(product.product_id)
        ui.show(product.name + " now has " + str(updated.stock) + " in stock.")


# ---------------------------------------------------------------------------
# Reports menu
# ---------------------------------------------------------------------------
def reports_menu():
    while True:
        ui.heading("Reports")
        options = []
        for number, report in enumerate(reports.REPORTS, start=1):
            options.append((str(number), report["title"]))
        options.append(("0", "Back"))

        choice = ui.ask_menu(options)
        if choice == "0":
            return
        report = reports.REPORTS[int(choice) - 1]
        ui.heading(report["title"])
        ui.show(report["note"])
        print()
        ui.show_table(reports.run_report(report))
        ui.pause()


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------
def main():
    ui.title("CampusMart")

    try:
        database.connect()
    except Exception as problem:
        print("  Could not connect to the database.")
        print("  Is PostgreSQL running? Try: docker compose up -d")
        print("  Details: " + str(problem))
        return

    ui.show("Connected to the database.")

    while True:
        ui.heading("Main menu")
        choice = ui.ask_menu([
            ("1", "Sign in as a customer"),
            ("2", "Sign in as staff"),
            ("3", "Browse the catalog"),
            ("4", "Reports"),
            ("0", "Quit"),
        ])

        if choice == "0":
            break
        elif choice == "1":
            customer = ui.ask_choice("Who are you", store.get_all_customers())
            if customer is not None:
                customer_menu(customer)
        elif choice == "2":
            staff = ui.ask_choice("Who are you", store.get_all_staff())
            if staff is not None:
                staff_menu(staff)
        elif choice == "3":
            catalog_menu()
        elif choice == "4":
            reports_menu()

    database.close()
    print("\n  Goodbye.")


if __name__ == "__main__":
    main()
