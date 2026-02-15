import psycopg2  # The PostgreSQL driver

# --- DATABASE CONFIGURATION DICTIONARY ---
# This dictionary acts as a single source of truth for your credentials.
# If you change your password, you only change it HERE, not in 50 other files.
DB_CONFIG = {
    "host": "localhost",              # "localhost" means the database is on YOUR machine.
    "database": "enterprise_segmentation", # The specific database we created.
    "user": "postgres",               # The default superuser for PostgreSQL.
    "password": "5432"                # Your specific password (CHANGE THIS if needed).
}

def get_connection():
    """
    Establishes a secure connection to the PostgreSQL database.
    This function is imported by every other script in the project.
    """
    try:
        # **DB_CONFIG unpacks the dictionary into arguments:
        # connect(host="localhost", user="postgres", ...)
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
        
    except Exception as e:
        # Error Handling: If the DB is down, this prints a clear error message.
        print(f"ERROR: Could not connect to database. {e}")
        # We re-raise the error to stop the program immediately (Fail Fast).
        raise e