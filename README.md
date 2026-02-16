# Enterprise Customer Segmentation System (AI-Driven)

An end-to-end Machine Learning pipeline that transforms raw transactional data into actionable business intelligence. This system uses **K-Means Clustering** to segment customers and a **Weighted ROI Optimizer** for budget allocation.

## 🚀 System Architecture
1. **Data Layer**: PostgreSQL database housing 100k+ transactions.
2. **Feature Engineering**: Python pipeline calculating RFM and Behavioral metrics.
3. **AI Layer**: Scikit-Learn implementation of K-Means clustering.
4. **Presentation Layer**: Streamlit Executive Dashboard with real-time budget optimization.



## 🛠️ Installation & Setup

### 1. Prerequisites
* Python 3.10+
* PostgreSQL 15+
* pgAdmin 4

### 2. Database Configuration
1. Create a database named `enterprise_segmentation`.
2. Run the SQL script located in `/database/schema.sql` to initialize tables.
3. Update `config/db_config.py` with your PostgreSQL password.

### 3. Environment Setup
```bash
pip install -r requirements.txt

📈 Execution Steps
Run the scripts in this specific order from the root directory to populate the pipeline:

Generate & Load Data: python main.py

Compute Features: python run_pipeline.py

Run AI Clustering: python run_segmentation.py

Optimize Budget: python run_optimization.py

Launch Dashboard: streamlit run dashboard/dashboard_app.py

🧠 Model Logic & AI Features
Clustering Engine: Uses K-Means Clustering to group customers based on 6D feature vectors (RFM + Behavioral ratios).

Feature Engineering:

RFM: Measures customer value and churn risk.

Behavioral: Calculates Online Shopping Ratio and Discount Sensitivity.
    
Budget Optimization: A custom algorithm that assigns weights to segments (e.g., "Whales" vs "Churn Risks") to distribute marketing funds for maximum ROI.

📊 Dashboard Capabilities
Segment Breakdown: Visualize the percentage of your customer base in each AI-defined category.

Interactive Budgeting: Use the sidebar to adjust total marketing spend and see instant allocation changes.

Deep-Dive Analytics: Compare spending patterns across different regions and product categories.
---

## 👤 Author
* **Ajay Solanki** - *Lead Developer & Data Engineer*
* GitHub: [https://github.com/ajsolanki2004]
* LinkedIn: [https://www.linkedin.com/in/ajay-solanki-65b9b8337/]
