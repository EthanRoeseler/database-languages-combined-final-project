#used to insert sample data

import os
import psycopg

from src import database

SQL_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "sql", "schema_and_seed.sql")


def create_database_if_needed():
    connection = psycopg.connect(database.connection_string("postgres"))
    connection.autocommit = True
    cursor = connection.cursor()
    cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (database.NAME,))
    already_there = cursor.fetchone()
    if already_there is None:
        cursor.execute("CREATE DATABASE " + database.NAME)
        print("  Created database '" + database.NAME + "'.")
    else:
        print("  Database '" + database.NAME + "' already exists.")
    cursor.close()
    connection.close()


def main():
    print("=" * 70)
    print(" CampusMart database setup")
    print("=" * 70)

    try:
        create_database_if_needed()
    except Exception as problem:
        print("  Could not reach PostgreSQL.")
        print("  Is it running? Try: docker compose up -d")
        print("  Details: " + str(problem))
        return

    sql_file = open(SQL_FILE, "r", encoding="utf-8")
    script = sql_file.read()
    sql_file.close()

    print("  Running schema_and_seed.sql ...")
    database.run_script(script)
    print("  Tables created and sample data loaded.")

    print()
    tables = ["customer", "staff", "product", "credit_card",
              "purchase", "purchase_item", "review"]
    for table in tables:
        row = database.run_one("SELECT COUNT(*) AS how_many FROM " + table)
        print("  " + table.ljust(16) + str(row["how_many"]) + " rows")

    database.close()
    print()
    print("  Done. Start the program with:  python -m src.cli")


if __name__ == "__main__":
    main()
