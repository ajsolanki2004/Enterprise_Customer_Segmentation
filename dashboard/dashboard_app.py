import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

# --- PATH HACK (CRITICAL) ---
# Python sometimes can't find the 'config' folder if you run from a subfolder.
# This line forces Python to look in the root directory.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config.db_config import get_connection

# Page Config: Sets the browser tab title and layout
st.set_page_config(page_title="Enterprise Customer Segmentation", layout="wide")

# --- DATA LOADING FUNCTIONS ---
# We use a function here so we can easily refresh data without restarting the app.
def load_data():
    conn = get_connection()
    
    # Query 1: Segment Stats (The High-Level View)
    # We aggregate data inside SQL for speed.
    query_segments = """
        SELECT 
            cs.segment_label, 
            COUNT(*) as count, 
            AVG(cf.monetary) as avg_spend, 
            AVG(cf.recency) as avg_recency,
            AVG(cf.online_ratio) as online_affinity 
        FROM customer_segments cs
        JOIN customer_features cf ON cs.customer_id = cf.customer_id
        GROUP BY cs.segment_label;
    """
    df_segments = pd.read_sql(query_segments, conn)
    
    # Query 2: Recent Transactions (The "Live" Feed)
    # Shows the last 50 transactions to prove the system is tracking real-time activity.
    query_trans = """
        SELECT t.transaction_id, t.transaction_date, t.amount, t.product_category, cs.segment_label
        FROM transactions t
        JOIN customer_segments cs ON t.customer_id = cs.customer_id
        ORDER BY t.transaction_date DESC LIMIT 50;
    """
    df_trans = pd.read_sql(query_trans, conn)
    
    conn.close()
    return df_segments, df_trans

# --- SIDEBAR CONTROL (The "What-If" Simulator) ---
st.sidebar.title("🔧 Control Panel")
st.sidebar.markdown("Use this to simulate budget scenarios.")

# INPUT WIDGET: This number is connected to the optimization logic below.
budget_input = st.sidebar.number_input("Marketing Budget ($)", min_value=1000, value=50000, step=5000)

# --- MAIN DASHBOARD LAYOUT ---
st.title("📊 Enterprise Customer Intelligence System")
st.markdown("### Real-time AI Segmentation & Optimization Engine")

# Load Data inside a Try/Except block to handle database errors gracefully
try:
    df_segments, df_trans = load_data()
    
    # --- SECTION 1: TOP KPI METRICS (The "Executive Summary") ---
    col1, col2, col3, col4 = st.columns(4)
    
    total_customers = df_segments['count'].sum()
    # Calculate weighted average spend
    avg_system_spend = (df_segments['avg_spend'] * df_segments['count']).sum() / total_customers
    # Find the segment with the highest spending
    top_segment = df_segments.loc[df_segments['avg_spend'].idxmax()]['segment_label']
    
    col1.metric("Total Customers", f"{total_customers:,}")
    col2.metric("Avg. Spend / User", f"${avg_system_spend:,.2f}")
    col3.metric("Most Valuable Segment", top_segment)
    col4.metric("Active Segments", len(df_segments))
    
    st.divider()

    # --- SECTION 2: VISUALIZATIONS ---
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("1️⃣ Customer Tribes (Distribution)")
        # Pie Chart: Shows WHO our customers are (mostly Casuals? mostly VIPs?)
        fig_pie = px.pie(df_segments, names='segment_label', values='count', hole=0.4,
                         color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_right:
        st.subheader("2️⃣ Value Analysis (Avg Spend per Person)")
        # Bar Chart: Shows HOW MUCH each group is worth.
        # This visually proves why we need to target VIPs.
        fig_bar = px.bar(df_segments, x='segment_label', y='avg_spend', color='segment_label',
                         text_auto='$.2f', title="Whales vs. Casuals")
        st.plotly_chart(fig_bar, use_container_width=True)

    st.divider()

    # --- SECTION 3: THE AI BRAIN (Real-Time Optimization) ---
    st.header(f"💰 AI Budget Optimizer (Allocation for ${budget_input:,})")
    
    # RE-RUNNING THE MATH: 
    # We re-calculate the budget allocation right here in the dashboard.
    # This allows the user to change the Sidebar Input and see the table update INSTANTLY.
    
    # 1. Invert Recency (Lower is better)
    df_segments['recency_score'] = 1 / (df_segments['avg_recency'] + 1)
    
    # 2. Apply the Weighted Formula (50% Spend, 30% Recency, 20% Online)
    df_segments['roi_weight'] = (
        (0.5 * df_segments['avg_spend']) + 
        (0.3 * df_segments['recency_score'] * 1000) + 
        (0.2 * df_segments['online_affinity'] * 1000)
    )
    
    # 3. Allocate the User's Input Budget
    df_segments['allocation_score'] = df_segments['roi_weight'] * df_segments['count']
    total_score = df_segments['allocation_score'].sum()
    df_segments['allocated_budget'] = (df_segments['allocation_score'] / total_score) * budget_input
    
    # 4. Display the Optimized Table with Conditional Formatting (Green Gradient)
    display_cols = ['segment_label', 'count', 'allocated_budget']
    st.dataframe(
        df_segments[display_cols].sort_values(by='allocated_budget', ascending=False)
        .style.format({'allocated_budget': '${:,.2f}'})
        .background_gradient(subset=['allocated_budget'], cmap='Greens'),
        use_container_width=True
    )
    
    st.info("💡 **Insight:** The AI allocates more budget to 'Whales' and 'Loyal' customers because they yield a higher Return on Ad Spend (ROAS).")

    # --- SECTION 4: LIVE FEED ---
    st.divider()
    st.subheader("📡 Live Transaction Feed")
    st.dataframe(df_trans, use_container_width=True)

except Exception as e:
    st.error(f"❌ Connection Error: {e}")
    st.warning("Please ensure your PostgreSQL database is running.")