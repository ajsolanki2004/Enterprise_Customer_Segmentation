# segmentation/segmentation_pipeline.py

from config.db_config import get_connection
# Importing the AI logic we wrote in the previous file
from segmentation.clustering import perform_clustering, label_segments
import logging

logging.basicConfig(level=logging.INFO)


def run_segmentation_pipeline():
    """
    Orchestrates the AI process:
    1. Runs K-Means Clustering.
    2. Labels the clusters (Whale, Churned, etc.).
    3. Updates the database with these new labels.
    """

    logging.info("Running segmentation pipeline...")

    # Step 1: Execute the AI
    # perform_clustering returns the dataframe with 'cluster_id' attached.
    clustered_df, _ = perform_clustering(k=4)

    # Step 2: Apply Human Labels
    # Converts "Cluster 0" into "Whale / VIP"
    labeled_df = label_segments(clustered_df)

    conn = get_connection()
    cursor = conn.cursor()

    # Step 3: Save results to Database
    # We iterate through the AI results and update the main feature table.
    for _, row in labeled_df.iterrows():
        cursor.execute("""
            -- UPDATE LOGIC
            -- We don't insert new rows here. The customer already exists.
            -- We just tag them with their new 'segment_label'.
            UPDATE customer_features
            SET segment_label = %s
            WHERE customer_id = %s;
        """, (row["segment_label"], row["customer_id"]))

    conn.commit()
    conn.close()

    logging.info("Segmentation pipeline completed.")