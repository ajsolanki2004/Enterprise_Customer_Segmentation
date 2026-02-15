from segmentation.clustering import run_segmentation_pipeline
import logging

# Configure logging
# This ensures that we can see exactly when the AI model finishes training
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

if __name__ == "__main__":
    print("🧠 Starting AI Segmentation Engine...")
    
    # --- MODEL EXECUTION ---
    try:
        # This calls the orchestrator we built in File 7.
        # It handles: Loading Scaled Data -> K-Means Fit -> Labeling -> DB Update.
        run_segmentation_pipeline()
        
        print("\n✅ SUCCESS! Segmentation Complete.")
        print("   Check your 'customer_segments' table in the database.")
        
    except Exception as e:
        # Helpful error message for common database setup mistakes
        print(f"\n❌ ERROR: {e}")
        print("   Make sure you created the 'customer_segments' table in SQL first!")