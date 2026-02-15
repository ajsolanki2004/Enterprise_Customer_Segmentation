import pandas as pd
import numpy as np
from config.db_config import get_connection
import logging

logging.basicConfig(level=logging.INFO)

def fetch_segment_stats():
    """
    Retrieves the aggregated stats for each segment to feed the optimizer.
    """
    conn = get_connection()
    # Join Segments (Who they are) with Features (What they did)
    query = """
        SELECT 
            cs.segment_label,
            COUNT(*) as segment_size,
            AVG(cf.monetary) as avg_spend,
            AVG(cf.recency) as avg_recency,
            AVG(cf.online_ratio) as online_affinity
        FROM customer_segments cs
        JOIN customer_features cf ON cs.customer_id = cf.customer_id
        GROUP BY cs.segment_label;
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def optimize_budget(total_budget=50000):
    """
    Allocates budget using a Weighted ROI Strategy.
    Input: Total Budget (e.g., $50,000)
    Output: Table showing exactly how much to spend on each group.
    """
    logging.info(f"Starting Budget Optimization for ${total_budget}...")
    
    df = fetch_segment_stats()
    
    if df.empty:
        logging.warning("No segment data found.")
        return None

    # --- OPTIMIZATION LOGIC (The "Math" part for your Viva) ---
    
    # 1. Normalize Recency (The "Inverse" Problem)
    # Problem: High Recency (100 days ago) is BAD. Low Recency (1 day ago) is GOOD.
    # Solution: We invert it (1 / Recency).
    # We add +1 to avoid "Division by Zero" errors if Recency is 0.
    df['recency_score'] = 1 / (df['avg_recency'] + 1) 
    
    # 2. ROI Weight Calculation (The Secret Sauce)
    # I designed a custom formula to score each segment's value.
    # - 50% Weight on Spending (We want rich customers)
    # - 30% Weight on Recency (We want active customers)
    # - 20% Weight on Online (We want digital users)
    # Multiplied by 1000 to bring small decimals up to readable numbers.
    df['roi_weight'] = (
        (0.5 * df['avg_spend']) + 
        (0.3 * df['recency_score'] * 1000) + 
        (0.2 * df['online_affinity'] * 1000)
    )
    
    # 3. Calculate Allocation
    # Formula: Score * Population Size
    # Why? A segment might have high ROI, but if it only has 2 people, we shouldn't give it all the money.
    # This balances "Quality" (ROI) with "Quantity" (Size).
    df['allocation_score'] = df['roi_weight'] * df['segment_size']
    
    # 4. The Final Split
    # We calculate the percentage of the Total Score this segment owns.
    total_score = df['allocation_score'].sum()
    
    # Example: If Whales have 60% of the total score, they get 60% of the $50k.
    df['allocated_budget'] = (df['allocation_score'] / total_score) * total_budget
    
    # Calculate per-customer spend (How much to spend on Facebook Ads per person)
    df['budget_per_customer'] = df['allocated_budget'] / df['segment_size']
    
    # Formatting for clean display
    df['allocated_budget'] = df['allocated_budget'].round(2)
    df['budget_per_customer'] = df['budget_per_customer'].round(2)
    
    # Return sorted so the biggest opportunities are at the top
    return df.sort_values(by='allocated_budget', ascending=False)

if __name__ == "__main__":
    # Test run to verify the math works
    result = optimize_budget(50000)
    print("\n💰 OPTIMAL BUDGET ALLOCATION 💰")
    print(result[['segment_label', 'segment_size', 'allocated_budget', 'budget_per_customer']].to_string(index=False))