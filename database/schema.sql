-- 1. Create the Transactions/Main Data Table
CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    signup_date DATE,
    region VARCHAR(50)
);

CREATE TABLE transactions (
    transaction_id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id),
    transaction_date TIMESTAMP,
    amount DECIMAL(10, 2),
    product_category VARCHAR(50),
    channel VARCHAR(20),
    discount_applied BOOLEAN
);

-- 2. Create the AI Feature Table
CREATE TABLE customer_features (
    customer_id INT PRIMARY KEY REFERENCES customers(customer_id),
    recency INT,
    frequency INT,
    monetary DECIMAL(12, 2),
    online_ratio FLOAT,
    discount_ratio FLOAT,
    purchase_diversity INT,
    behavioral_bitmask INT,
    segment_label VARCHAR(50), -- Added after clustering
    last_updated TIMESTAMP DEFAULT NOW()
);

-- 3. Create the Results Table
CREATE TABLE customer_segments (
    customer_id INT PRIMARY KEY REFERENCES customers(customer_id),
    cluster_id INT,
    segment_label VARCHAR(50),
    last_updated TIMESTAMP DEFAULT NOW()
);