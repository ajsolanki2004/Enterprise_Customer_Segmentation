import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from config.db_config import get_connection
import logging

# Configure logging to track AI progress
logging.basicConfig(level=logging.INFO)

def load_feature_data():
    """
    Fetches the engineered features (RFM + Behavior) from the database.
    """
    conn = get_connection()
    query = """
        SELECT 
            customer_id,
            recency,
            frequency,
            monetary,
            online_ratio,
            discount_ratio,
            purchase_diversity
        FROM customer_features;
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def perform_clustering(n_clusters=4):
    """
    Executes K-Means clustering.
    This is where the 'Unsupervised Learning' happens.
    """
    logging.info("Starting clustering process...")
    
    # 1. Load Data
    df = load_feature_data()
    if df.empty:
        logging.warning("No data found in customer_features table!")
        return None

    # 2. Preprocessing (CRITICAL STEP)
    # We MUST scale the data. 
    # Why? 'Monetary' is in thousands ($5000), 'Frequency' is small (5).
    # Without scaling, K-Means would only look at Money and ignore everything else.
    # StandardScaler forces all features to have Mean=0 and Variance=1.
    feature_cols = ['recency', 'frequency', 'monetary', 'online_ratio', 'discount_ratio', 'purchase_diversity']
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(df[feature_cols])

    # 3. K-Means Algorithm
    # We ask the AI to find 'n' centers of gravity in the data.
    # random_state=42 ensures the results are reproducible (same result every time).
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df['cluster_id'] = kmeans.fit_predict(scaled_data)

    logging.info(f"Clustering completed. Assigned {n_clusters} clusters.")
    
    return df, kmeans, scaler

def auto_label_segments(df):
    """
    INTERPRETABILITY LAYER:
    The AI gives us numbers (Cluster 0, 1, 2). Business people hate numbers.
    This function analyzes the stats of each cluster and gives them a HUMAN name.
    """
    # Calculate averages per cluster to understand their "personality"
    summary = df.groupby('cluster_id').mean(numeric_only=True)
    
    labels = {}
    
    for cluster_id, row in summary.iterrows():
        # --- RULE-BASED LOGIC ---
        
        # If they spend 1.5x the average --> They are VIPs
        if row['monetary'] > summary['monetary'].mean() * 1.5:
            label = "Whale / VIP"
        
        # If they haven't bought in a long time (High Recency) --> They are Churned
        elif row['recency'] > summary['recency'].mean() * 1.5:
            label = "Churned / Dormant"
        
        # If they use discounts > 60% of the time --> Bargain Hunters
        elif row['discount_ratio'] > 0.6:
            label = "Bargain Hunter"
        
        # If they buy often --> Loyalists
        elif row['frequency'] > summary['frequency'].mean():
            label = "Loyal Regular"
        
        # Everyone else --> Casuals
        else:
            label = "Casual Buyer"
            
        labels[cluster_id] = label
        
    # Map the human labels back to the dataframe
    df['segment_label'] = df['cluster_id'].map(labels)
    return df

def save_segments_to_db(df):
    """
    Saves the AI results back to PostgreSQL using High-Performance Bulk Insert.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    logging.info("Saving segments to database...")
    
    # Prepare data for bulk insertion (List of Tuples)
    data_tuples = list(df[['customer_id', 'cluster_id', 'segment_label']].itertuples(index=False, name=None))
    
    # UPSERT QUERY (Insert or Update)
    # If the customer already exists, we update their segment.
    # This allows us to run the model every week and keep data fresh.
    query = """
        INSERT INTO customer_segments (customer_id, cluster_id, segment_label, last_updated)
        VALUES (%s, %s, %s, NOW())
        ON CONFLICT (customer_id) 
        DO UPDATE SET 
            cluster_id = EXCLUDED.cluster_id,
            segment_label = EXCLUDED.segment_label,
            last_updated = NOW();
    """
    
    try:
        # executemany is 100x faster than looping through rows
        cursor.executemany(query, data_tuples)
        conn.commit()
        logging.info(f"Successfully saved {len(data_tuples)} customer segments.")
    except Exception as e:
        logging.error(f"Database Error: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def run_segmentation_pipeline():
    # Orchestrator function
    df, _, _ = perform_clustering(n_clusters=5)
    if df is not None:
        df_labeled = auto_label_segments(df)
        save_segments_to_db(df_labeled)

if __name__ == "__main__":
    run_segmentation_pipeline()