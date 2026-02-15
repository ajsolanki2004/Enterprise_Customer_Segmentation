import pandas as pd
from datetime import datetime
from config.db_config import get_connection
import logging

# Configure logging so we can track the script's progress in the terminal
logging.basicConfig(level=logging.INFO)


def calculate_rfm():
    """
    Calculates RFM (Recency, Frequency, Monetary) metrics.
    This acts as the 'base layer' for our AI model.
    """

    logging.info("Starting RFM computation...")

    conn = get_connection()

    # --- THE SQL ENGINE ---
    # We use SQL for the heavy lifting (Aggregation) because it's faster than Python for this.
    query = """
        SELECT 
            c.customer_id,
            -- Recency Setup: Find the LAST time they appeared
            MAX(t.transaction_date) AS last_purchase_date,
            -- Frequency: How many times have they bought?
            COUNT(t.transaction_id) AS frequency,
            -- Monetary: Sum of all spending
            COALESCE(SUM(t.amount), 0) AS monetary
        FROM customers c
        -- Use LEFT JOIN to keep customers with zero purchases
        LEFT JOIN transactions t 
            ON c.customer_id = t.customer_id
        GROUP BY c.customer_id;
    """

    # Execute query and load into Pandas
    df = pd.read_sql(query, conn)
    conn.close()

    today = datetime.now()

    # --- PYTHON LOGIC: RECENCY CALCULATION ---
    # Math: Recency = (Today - Last Purchase Date)
    # Result is in "Days"
    df['recency'] = (
        today - pd.to_datetime(df['last_purchase_date'])
    ).dt.days.fillna(9999) 
    # ^ KEY LOGIC: If date is NULL (never bought), fill with 9999.
    # This acts as "Infinity", pushing these users far away in the clustering model.

    # Cleaning: Fill NaNs with 0 for people who haven't bought yet
    df['frequency'] = df['frequency'].fillna(0)
    df['monetary'] = df['monetary'].fillna(0)

    # Filter to keep only the columns we need for the AI
    rfm_df = df[['customer_id', 'recency', 'frequency', 'monetary']]

    logging.info("RFM computation completed.")
    return rfm_df