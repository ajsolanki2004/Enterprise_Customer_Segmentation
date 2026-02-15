# Import the tools we built in Files 1, 2, and 3
from data.generators.customer_generator import generate_customers
from data.generators.transaction_generator import generate_transactions
from data.ingestion.db_loader import load_dataframe

print("Generating customers...")
# Step 1: Create 10,000 customers in Python memory
# This uses the Faker library logic we wrote in File 1.
customers_df = generate_customers(10000)

print("Loading customers to DB...")
# Step 2: Push them to PostgreSQL
# This uses the efficient 'executemany' loader we wrote in File 3.
load_dataframe(customers_df, "customers")

print("Generating transactions...")
# Step 3: Create 100,000 transactions
# This uses the weighted probability logic (File 2) to ensure realistic patterns.
# We pass '10000' so the transactions link correctly to the customers we just made.
transactions_df = generate_transactions(10000, 100000)

print("Loading transactions to DB...")
# Step 4: Push transactions to PostgreSQL
load_dataframe(transactions_df, "transactions")

print("Data generation & loading completed.")