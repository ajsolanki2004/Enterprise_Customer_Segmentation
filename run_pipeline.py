from features.feature_pipeline import run_feature_pipeline
import logging

# Configure logging to show us what's happening
# format='%(asctime)s...' adds a timestamp to every message.
# This helps in production to know EXACTLY when the script ran.
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

if __name__ == "__main__":
    print("🚀 Starting Feature Engineering Pipeline...")
    
    # --- ROBUST ERROR HANDLING ---
    # We wrap the main logic in a try-except block.
    # If the database is down or the table is missing, this catches the error.
    try:
        run_feature_pipeline()
        
        print("\n✅ SUCCESS! Feature Engineering Complete.")
        print("   The 'customer_features' table has been populated.")
        print("   You are now ready for Layer 4: AI Segmentation.")
        
    except Exception as e:
        # Instead of crashing with a messy error code, we print a helpful message.
        print(f"\n❌ ERROR: {e}")
        print("   Check if your 'customer_features' table exists in the database.")