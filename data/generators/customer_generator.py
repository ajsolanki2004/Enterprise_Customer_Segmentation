from faker import Faker  # Library to generate realistic fake data
import pandas as pd      # Standard library for data manipulation

# Initialize the Faker generator (The engine that creates names, emails, etc.)
fake = Faker()

def generate_customers(n=10000):
    """
    Simulates a user database by generating 'n' synthetic customer profiles.
    Default: 10,000 customers.
    """
    data = [] # List to hold customer dictionaries

    # Loop 'n' times to create each customer one by one
    # We use '_' because we don't care about the loop count number, just the action
    for _ in range(n):
        data.append({
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            
            # CRITICAL: We use .unique.email() to ensure no two customers have the same email.
            # This mimics a real database Primary Key constraint.
            "email": fake.unique.email(),
            
            # Generates a signup date randomly over the last 3 years (-3y)
            # This is important to calculate "Recency" later in the project.
            "signup_date": fake.date_between(start_date='-3y', end_date='today'),
            
            "country": fake.country(),
            "city": fake.city()
        })

    # Convert the list of dictionaries into a Pandas DataFrame (Table format)
    # This makes it compatible with our SQL Loader later.
    return pd.DataFrame(data)