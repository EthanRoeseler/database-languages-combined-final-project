def title(text):
    print()
    print("=" * 70)
    print(" " + text)
    print("=" * 70)


def heading(text):
    print()
    print(text)
    print("-" * 70)


def show(text):
    print("  " + text)


#Print any list of objects
def show_list(items):
    if len(items) == 0:
        print("  (nothing to show)")
        return
    for item in items:
        print("  " + str(item))


COLUMN_WIDTH = 22


#Print query results as a table
def show_table(rows):
    if len(rows) == 0:
        print("  (no rows)")
        return

    columns = list(rows[0].keys())

    print("  " + "".join(name.upper().ljust(COLUMN_WIDTH) for name in columns))
    print("  " + "-" * (COLUMN_WIDTH * len(columns)))
    for row in rows:
        print("  " + "".join(format_value(row[name]).ljust(COLUMN_WIDTH)
                             for name in columns))
    print()
    print("  " + str(len(rows)) + " row(s)")


#Turbo-print a single row as a table with two columns: field name and value
def format_value(value):
    if value is None:
        return "-"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float) or type(value).__name__ == "Decimal":
        return format(value, ",.2f")
    text = str(value)
    if len(text) > COLUMN_WIDTH - 2:
        text = text[:COLUMN_WIDTH - 3] + "."
    return text


def ask(question, default=None):
    while True:
        if default is None:
            answer = input("  " + question + ": ").strip()
        else:
            answer = input("  " + question + " [" + default + "]: ").strip()
            if answer == "":
                return default
        if answer != "":
            return answer


def ask_optional(question):
    answer = input("  " + question + " (press Enter to skip): ").strip()
    if answer == "":
        return None
    return answer


def ask_int(question, smallest=None, largest=None):
    while True:
        answer = input("  " + question + ": ").strip()
        try:
            number = int(answer)
        except ValueError:
            print("  Please type a whole number.")
            continue
        if smallest is not None and number < smallest:
            print("  Must be at least " + str(smallest) + ".")
            continue
        if largest is not None and number > largest:
            print("  Must be at most " + str(largest) + ".")
            continue
        return number


def ask_money(question):
    while True:
        answer = input("  " + question + ": ").strip().replace("$", "")
        try:
            amount = float(answer)
        except ValueError:
            print("  Please type a number, like 24.99")
            continue
        if amount < 0:
            print("  Amount cannot be negative.")
            continue
        return amount


def ask_yes_no(question):
    answer = input("  " + question + " (y/n): ").strip().lower()
    return answer.startswith("y")


#Options is a list of key label pairs. Returns the key the user picked.
def ask_menu(options):
    print()
    for key, label in options:
        print("   " + key + ") " + label)
    valid_keys = [option[0] for option in options]
    while True:
        choice = input("\n  Choose: ").strip()
        if choice in valid_keys:
            return choice
        print("  Please pick one of: " + ", ".join(valid_keys))


#Show a #d list of items and returns the one that is picked
def ask_choice(question, items):
    if len(items) == 0:
        print("  (nothing to choose from)")
        return None
    for number, item in enumerate(items, start=1):
        print("   " + str(number).rjust(2) + ") " + str(item))
    print("    0) cancel")
    while True:
        answer = input("\n  " + question + ": ").strip()
        try:
            picked = int(answer)
        except ValueError:
            print("  Please type a number from the list.")
            continue
        if picked == 0:
            return None
        if 1 <= picked <= len(items):
            return items[picked - 1]
        print("  That number is not on the list.")


def pause():
    input("\n  (press Enter to continue) ")
