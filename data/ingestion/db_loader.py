import psycopg2  # The standard driver to talk to PostgreSQL
from config.db_config import DB_CONFIG  # Importing credentials (host, user, password)

def get_connection():
    """
    Creates a secure connection to the database.
    """
    # We use ** (double asterisk) to 'unpack' the dictionary.
    # It converts {'user': 'postgres'} into user='postgres'.
    return psycopg2.connect(**DB_CONFIG)

def load_dataframe(df, table_name):
    """
    A universal function to load ANY Pandas DataFrame into ANY SQL table.
    This makes the code modular and reusable.
    """
    conn = get_connection()
    cursor = conn.cursor()  # The 'Cursor' is like a pointer that executes SQL commands

    # 1. Dynamic Column Handling
    # We don't hardcode names like "first_name". We read them from the DataFrame.
    # Result: "first_name, last_name, email"
    cols = ','.join(df.columns)

    # 2. SQL Injection Protection
    # We create a string of placeholders: "%s, %s, %s"
    # This tells SQL: "Expect 3 values here, but don't let them execute code."
    values = ','.join(['%s'] * len(df.columns))

    # 3. Construct the Query
    # Result: INSERT INTO customers (name, email) VALUES (%s, %s)
    insert_query = f"INSERT INTO {table_name} ({cols}) VALUES ({values})"

    # 4. Bulk Insert Loop
    # We use .itertuples() because it is much FASTER than .iterrows()
    for row in df.itertuples(index=False):
        # We pass the data as a tuple. The library handles the safe insertion.
        cursor.execute(insert_query, tuple(row))

    # 5. Commit Transaction
    # If we don't run this, the data stays in memory and never saves to the DB.
    conn.commit()
    
    # 6. Clean up connections to prevent memory leaks
    cursor.close()
    conn.close()