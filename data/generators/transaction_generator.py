import random            # For generating random numbers and choices
from faker import Faker  # For dates (making sure they look real)
import pandas as pd      # For data manipulation

fake = Faker()

def generate_transactions(n_customers=10000, n_transactions=100000):
    """
    Generates synthetic transaction history linked to customer IDs.
    Simulates real-world buying habits (bias towards online, discount usage).
    """
    data = []

    print(f"Generating {n_transactions} transactions with behavioral data...")

    for _ in range(n_transactions):
        # --- BEHAVIORAL LOGIC STARTS HERE ---
        
        # 1. Channel Preference Logic
        # We don't just use random.choice(). We use random.choices() with WEIGHTS.
        # This simulates that 70% of people buy Online, 30% In-Store.
        # The AI will later pick this up to create "Digital Native" segments.
        channel = random.choices(['Online', 'In-Store'], weights=[0.7, 0.3])[0]
        
        # 2. Discount Sensitivity Logic
        # Simulates that only 20% of transactions happen with a coupon.
        # Ideally, the AI will group people who ALWAYS have this set to True.
        is_discount = random.random() < 0.2 

        data.append({
            # FOREIGN KEY LINK:
            # We pick a random ID between 1 and n_customers.
            # This ensures every transaction belongs to a valid customer in our database.
            "customer_id": random.randint(1, n_customers),
            
            # DATE LOGIC:
            # Spans 2 years to allow for "Churn" analysis (people who haven't bought recently).
            "transaction_date": fake.date_time_between(start_date='-2y', end_date='now'),
            
            # MONETARY LOGIC:
            # Random spend between $10 and $1000.
            "amount": round(random.uniform(10, 1000), 2),
            
            "product_category": random.choice(
                ["Electronics", "Fashion", "Home", "Sports", "Beauty"]
            ),
            "payment_method": random.choice(
                ["Credit Card", "UPI", "Debit Card", "Net Banking"]
            ),
            
            # Store the behavioral features we calculated above
            "channel": channel,
            "discount_applied": is_discount
        })

    # Return as DataFrame for easy SQL insertion
    return pd.DataFrame(data)