# features/behavioral_features.py

import pandas as pd
from config.db_config import get_connection
import logging

logging.basicConfig(level=logging.INFO)


def calculate_behavioral_features():
    """
    Computes advanced behavioral metrics beyond standard RFM.
    This helps identify 'Digital Natives' vs 'Store Shoppers'.
    """

    logging.info("Starting behavioral feature computation...")

    conn = get_connection()

    # --- ADVANCED SQL AGGREGATION ---
    # We use Conditional Aggregation (CASE WHEN) to pivot data inside the query.
    query = """
        SELECT
            customer_id,
            
            -- Metric 1: Online Ratio
            -- Formula: (Online Txns / Total Txns)
            -- 1.0 = Pure Online, 0.0 = Pure Retail
            SUM(CASE WHEN channel = 'Online' THEN 1 ELSE 0 END)::float 
                / NULLIF(COUNT(*),0) AS online_ratio,

            -- Metric 2: Discount Sensitivity
            -- High value means they mostly buy during sales
            SUM(CASE WHEN discount_applied = TRUE THEN 1 ELSE 0 END)::float
                / NULLIF(COUNT(*),0) AS discount_ratio,

            -- Metric 3: Category Diversity
            -- Count of unique product categories purchased
            COUNT(DISTINCT product_category) AS purchase_diversity

        FROM transactions
        GROUP BY customer_id;
    """

    df = pd.read_sql(query, conn)
    conn.close()

    df = df.fillna(0)

    # --- FEATURE ENGINEERING: BITMASKING ---
    # This is a cool trick. We compress 3 boolean flags into a single integer.
    # bit 1 (Value 1) = heavy online user (> 60% online)
    # bit 2 (Value 2) = discount dependent (> 50% discount usage)
    # bit 3 (Value 4) = high diversity (> 5 categories)
    
    # Example: A score of 7 (1+2+4) means they are Online + Discount + Diverse (A "Pro User").
    
    df['behavioral_bitmask'] = (
        (df['online_ratio'] > 0.6).astype(int) * 1 +
        (df['discount_ratio'] > 0.5).astype(int) * 2 +
        (df['purchase_diversity'] > 5).astype(int) * 4
    )

    logging.info("Behavioral feature computation completed.")

    return df