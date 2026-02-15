import pandas as pd
from config.db_config import get_connection
# Importing the two previous feature scripts we wrote
from features.rfm_engine import calculate_rfm
from features.behavioral_features import calculate_behavioral_features
import logging

logging.basicConfig(level=logging.INFO)


def run_feature_pipeline():
    """
    Orchestrates the entire Feature Engineering process.
    1. Calculates RFM
    2. Calculates Behavioral stats
    3. Merges them
    4. Saves to 'customer_features' table
    """

    logging.info("Running full feature engineering pipeline...")

    # Step 1: Get the two pieces of the puzzle
    rfm_df = calculate_rfm()
    behavioral_df = calculate_behavioral_features()

    # Step 2: Merge them into one "Master DataFrame"
    # We use a LEFT JOIN on 'customer_id' to align the rows.
    final_df = pd.merge(
        rfm_df,
        behavioral_df,
        on='customer_id',
        how='left'
    ).fillna(0) # Safety: If behavioral data is missing, assume 0.

    conn = get_connection()
    cursor = conn.cursor()

    # Step 3: The UPSERT Logic (Update + Insert)
    # This loop saves the features to the database.
    for _, row in final_df.iterrows():
        cursor.execute("""
            INSERT INTO customer_features (
                customer_id,
                recency,
                frequency,
                monetary,
                online_ratio,
                discount_ratio,
                purchase_diversity,
                behavioral_bitmask,
                last_updated
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,NOW())
            
            -- UPSERT LOGIC (The "Smart" Save)
            -- If this customer ID already exists in the table...
            ON CONFLICT (customer_id)
            -- ...then UPDATE their numbers instead of crashing.
            DO UPDATE SET
                recency = EXCLUDED.recency,
                frequency = EXCLUDED.frequency,
                monetary = EXCLUDED.monetary,
                online_ratio = EXCLUDED.online_ratio,
                discount_ratio = EXCLUDED.discount_ratio,
                purchase_diversity = EXCLUDED.purchase_diversity,
                behavioral_bitmask = EXCLUDED.behavioral_bitmask,
                last_updated = NOW();
        """, tuple(row))

    conn.commit()
    conn.close()

    logging.info("Feature pipeline execution completed.")