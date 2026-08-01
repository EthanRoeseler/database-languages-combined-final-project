import os
import psycopg
from psycopg.rows import dict_row

# Connection settings. Change these if your PostgreSQL is set up differently,
# or set them as environment variables.
HOST = os.environ.get("DB_HOST", "localhost")
PORT = os.environ.get("DB_PORT", "5432")
NAME = os.environ.get("DB_NAME", "campusmart")
USER = os.environ.get("DB_USER", "postgres")
PASSWORD = os.environ.get("DB_PASSWORD", "postgres")

# We keep one open connection and reuse it for the whole program.
connection = None


def connection_string(database_name=NAME):
    return ("host=" + HOST + " port=" + PORT + " dbname=" + database_name
            + " user=" + USER + " password=" + PASSWORD)


#Open connection, called once when program starts
def connect():
    global connection
    if connection is None or connection.closed:
        # dict_row makes each result row act like a dictionary, so we can
        # write row["name"] instead of row[1].
        connection = psycopg.connect(connection_string(), row_factory=dict_row)
    return connection


def close():
    global connection
    if connection is not None and not connection.closed:
        connection.close()
    connection = None


# Run SQL queries and commands
def run_query(sql, values=None):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(sql, values)
    rows = cursor.fetchall()
    cursor.close()
    #Even a SELECT opens a transaction, and leaving it open holds a lock on the
    #tables, which blocks setup_db from dropping them. Commit closes it.
    conn.commit()
    return rows


#Run a query that returns one row, or None if there are no rows
def run_one(sql, values=None):
    rows = run_query(sql, values)
    if len(rows) == 0:
        return None
    return rows[0]


def run_insert(sql, values=None):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(sql, values)
    new_row = cursor.fetchone()
    conn.commit()
    cursor.close()
    return new_row


def run_command(sql, values=None):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(sql, values)
    changed = cursor.rowcount
    conn.commit()
    cursor.close()
    return changed


def run_script(sql):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(sql)
    conn.commit()
    cursor.close()
