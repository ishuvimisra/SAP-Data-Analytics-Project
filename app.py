"""
SAP Data Analytics Dashboard
app.py — Main Streamlit application

Run: streamlit run app.py
"""

import os
import sys
import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime

# ── Path setup ────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
DB_PATH = str(BASE_DIR / "data" / "warehouse" / "sap_analytics.db")
RAW_DIR = str(BASE_DIR / "data" / "raw")
sys.path.insert(0, str(BASE_DIR))

from src.ingestion import initialize_database, run_all_batches, get_db_connection

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SAP Data Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #003087 0%, #0050A0 60%, #0078D4 100%);
        padding: 1.5rem 2rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
        color: white;
    }
    .main-header h1 { color: white; margin: 0; font-size: 1.8rem; }
    .main-header p  { color: #cce0ff; margin: 0.3rem 0 0; font-size: 0.95rem; }

    .kpi-card {
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1.2rem;
        text-align: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        border-top: 4px solid #0050A0;
    }
    .kpi-value { font-size: 1.8rem; font-weight: 700; color: #003087; }
    .kpi-label { font-size: 0.82rem; color: #666; margin-top: 0.3rem; text-transform: uppercase; letter-spacing: 0.05em; }
    .kpi-delta { font-size: 0.8rem; color: #22aa55; margin-top: 0.2rem; }

    .section-title {
        font-size: 1.05rem; font-weight: 600;
        color: #003087; border-bottom: 2px solid #0050A0;
        padding-bottom: 0.4rem; margin: 1.5rem 0 1rem;
    }
    .badge-delivered  { background:#d4edda; color:#155724; padding:2px 8px; border-radius:12px; font-size:0.78rem; }
    .badge-transit    { background:#fff3cd; color:#856404; padding:2px 8px; border-radius:12px; font-size:0.78rem; }
    .badge-pending    { background:#f8d7da; color:#721c24; padding:2px 8px; border-radius:12px; font-size:0.78rem; }
</style>
""", unsafe_allow_html=True)


# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data(ttl=30)
def load_orders():
    if not Path(DB_PATH).exists():
        return pd.DataFrame()
    conn = get_db_connection(DB_PATH)
    df = pd.read_sql("SELECT * FROM sales_orders_fact ORDER BY order_date", conn)
    conn.close()
    return df

@st.cache_data(ttl=30)
def load_batch_runs():
    if not Path(DB_PATH).exists():
        return pd.DataFrame()
    conn = get_db_connection(DB_PATH)
    df = pd.read_sql("SELECT * FROM batch_runs ORDER BY run_timestamp DESC", conn)
    conn.close()
    return df

@st.cache_data(ttl=30)
def load_rejected():
    if not Path(DB_PATH).exists():
        return pd.DataFrame()
    conn = get_db_connection(DB_PATH)
    df = pd.read_sql("SELECT * FROM rejected_records", conn)
    conn.close()
    return df


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/5/59/SAP_2011_logo.svg", width=100)
    st.markdown("## SAP Analytics")
    st.markdown("---")

    # Ingest button
    st.markdown("### 🔄 Data Pipeline")
    if st.button("▶ Run Batch Ingestion", use_container_width=True, type="primary"):
        os.makedirs(Path(DB_PATH).parent, exist_ok=True)
        initialize_database(DB_PATH)
        with st.spinner("Ingesting CSV files..."):
            results = run_all_batches(RAW_DIR, DB_PATH)
        if results:
            st.success(f"✅ Processed {len(results)} file(s)")
            for r in results:
                st.write(f"**{r['batch_name']}**: {r['valid_rows']} valid, {r['rejected_rows']} rejected")
        else:
            st.warning("No CSV files found in data/raw/")
        st.cache_data.clear()
        st.rerun()

    st.markdown("---")
    st.markdown("### 🔍 Filters")

    df_all = load_orders()

    region_opts = ["All"] + sorted(df_all["region"].dropna().unique().tolist()) if not df_all.empty else ["All"]
    sel_region = st.selectbox("Region", region_opts)

    quarter_opts = ["All"] + sorted(df_all["order_quarter"].dropna().unique().tolist()) if not df_all.empty else ["All"]
    sel_quarter = st.selectbox("Quarter", quarter_opts)

    plant_opts = ["All"] + sorted(df_all["plant"].dropna().unique().tolist()) if not df_all.empty else ["All"]
    sel_plant = st.selectbox("Plant", plant_opts)

    delivery_opts = ["All"] + sorted(df_all["delivery_status"].dropna().unique().tolist()) if not df_all.empty else ["All"]
    sel_delivery = st.selectbox("Delivery Status", delivery_opts)

    st.markdown("---")
    st.markdown("**ℹ️ About**")
    st.caption("SAP Sales Order Analytics\nKIIT University Capstone\nBatch: SAP Data Analytics 2025–26")


# ── Apply filters ─────────────────────────────────────────────────────────────
df = df_all.copy() if not df_all.empty else pd.DataFrame()

if not df.empty:
    if sel_region != "All":
        df = df[df["region"] == sel_region]
    if sel_quarter != "All":
        df = df[df["order_quarter"] == sel_quarter]
    if sel_plant != "All":
        df = df[df["plant"] == sel_plant]
    if sel_delivery != "All":
        df = df[df["delivery_status"] == sel_delivery]


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>📊 SAP Sales Order Analytics Dashboard</h1>
    <p>End-to-End Data Analytics | SAP SD · FI · MM | KIIT University Capstone Project</p>
</div>
""", unsafe_allow_html=True)


# ── Empty state ───────────────────────────────────────────────────────────────
if df.empty:
    st.info("🚀 No data loaded yet. Click **▶ Run Batch Ingestion** in the sidebar to load your SAP sales data.")
    st.stop()


# ── KPI Row ───────────────────────────────────────────────────────────────────
total_revenue    = df["total_amount"].sum()
total_orders     = len(df)
avg_order_value  = df["total_amount"].mean()
billed_pct       = (df["billing_status"] == "Billed").sum() / total_orders * 100
delivered_pct    = (df["delivery_status"] == "Delivered").sum() / total_orders * 100
top_customer     = df.groupby("customer_name")["total_amount"].sum().idxmax()

c1, c2, c3, c4, c5, c6 = st.columns(6)
kpis = [
    (c1, f"₹{total_revenue/1e7:.2f} Cr", "Total Revenue", ""),
    (c2, f"{total_orders}", "Total Orders", ""),
    (c3, f"₹{avg_order_value/1000:.1f}K", "Avg Order Value", ""),
    (c4, f"{billed_pct:.1f}%", "Billing Rate", ""),
    (c5, f"{delivered_pct:.1f}%", "Delivery Rate", ""),
    (c6, top_customer.split()[0], "Top Customer", ""),
]
for col, val, label, delta in kpis:
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{val}</div>
            <div class="kpi-label">{label}</div>
        </div>""", unsafe_allow_html=True)


# ── Row 1: Revenue by Month + Region ─────────────────────────────────────────
st.markdown('<div class="section-title">Revenue Trends & Regional Distribution</div>', unsafe_allow_html=True)
col1, col2 = st.columns([3, 2])

with col1:
    monthly = (
        df.groupby(["order_year", "order_month"])["total_amount"]
        .sum().reset_index()
    )
    monthly["period"] = monthly["order_year"].astype(str) + "-" + monthly["order_month"].astype(str).str.zfill(2)
    fig_monthly = px.bar(
        monthly, x="period", y="total_amount",
        title="Monthly Revenue (INR)",
        color_discrete_sequence=["#0050A0"],
        labels={"total_amount": "Revenue (INR)", "period": "Month"},
    )
    fig_monthly.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        title_font_size=13, height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis=dict(gridcolor="#f0f0f0"),
        yaxis=dict(gridcolor="#f0f0f0"),
    )
    st.plotly_chart(fig_monthly, use_container_width=True)

with col2:
    region_rev = df.groupby("region")["total_amount"].sum().reset_index()
    fig_region = px.pie(
        region_rev, values="total_amount", names="region",
        title="Revenue by Region",
        color_discrete_sequence=["#003087", "#0050A0", "#0078D4", "#5BA3E8"],
        hole=0.4,
    )
    fig_region.update_layout(
        height=300, margin=dict(l=20, r=20, t=40, b=20),
        title_font_size=13, paper_bgcolor="white",
    )
    st.plotly_chart(fig_region, use_container_width=True)


# ── Row 2: Top Customers + Material Analysis ──────────────────────────────────
st.markdown('<div class="section-title">Customer & Material Analysis</div>', unsafe_allow_html=True)
col3, col4 = st.columns(2)

with col3:
    top_cust = (
        df.groupby("customer_name")["total_amount"].sum()
        .nlargest(8).reset_index().sort_values("total_amount")
    )
    fig_cust = px.bar(
        top_cust, x="total_amount", y="customer_name",
        orientation="h",
        title="Top 8 Customers by Revenue",
        color_discrete_sequence=["#0078D4"],
        labels={"total_amount": "Revenue (INR)", "customer_name": ""},
    )
    fig_cust.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        height=320, margin=dict(l=20, r=20, t=40, b=20),
        title_font_size=13,
        xaxis=dict(gridcolor="#f0f0f0"),
    )
    st.plotly_chart(fig_cust, use_container_width=True)

with col4:
    top_mat = (
        df.groupby("material_desc")["total_amount"].sum()
        .nlargest(8).reset_index().sort_values("total_amount")
    )
    fig_mat = px.bar(
        top_mat, x="total_amount", y="material_desc",
        orientation="h",
        title="Top 8 Materials by Revenue",
        color_discrete_sequence=["#003087"],
        labels={"total_amount": "Revenue (INR)", "material_desc": ""},
    )
    fig_mat.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        height=320, margin=dict(l=20, r=20, t=40, b=20),
        title_font_size=13,
        xaxis=dict(gridcolor="#f0f0f0"),
    )
    st.plotly_chart(fig_mat, use_container_width=True)


# ── Row 3: Delivery & Billing Status ─────────────────────────────────────────
st.markdown('<div class="section-title">Order Fulfilment & Billing Status</div>', unsafe_allow_html=True)
col5, col6, col7 = st.columns(3)

with col5:
    deliv_counts = df["delivery_status"].value_counts().reset_index()
    deliv_counts.columns = ["Status", "Count"]
    color_map = {"Delivered": "#22aa55", "In Transit": "#f0a500", "Pending": "#cc3333", "Cancelled": "#888"}
    fig_deliv = px.pie(
        deliv_counts, values="Count", names="Status",
        title="Delivery Status Mix",
        color="Status", color_discrete_map=color_map, hole=0.45,
    )
    fig_deliv.update_layout(height=260, margin=dict(l=10,r=10,t=40,b=10), title_font_size=13, paper_bgcolor="white")
    st.plotly_chart(fig_deliv, use_container_width=True)

with col6:
    bill_counts = df["billing_status"].value_counts().reset_index()
    bill_counts.columns = ["Status", "Count"]
    fig_bill = px.pie(
        bill_counts, values="Count", names="Status",
        title="Billing Status Mix",
        color_discrete_sequence=["#003087","#f0a500","#cc3333"], hole=0.45,
    )
    fig_bill.update_layout(height=260, margin=dict(l=10,r=10,t=40,b=10), title_font_size=13, paper_bgcolor="white")
    st.plotly_chart(fig_bill, use_container_width=True)

with col7:
    plant_rev = df.groupby("plant")["total_amount"].sum().reset_index()
    fig_plant = px.bar(
        plant_rev, x="plant", y="total_amount",
        title="Revenue by Plant",
        color_discrete_sequence=["#5BA3E8"],
        labels={"total_amount": "Revenue (INR)", "plant": "Plant Code"},
    )
    fig_plant.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        height=260, margin=dict(l=10,r=10,t=40,b=10),
        title_font_size=13,
        yaxis=dict(gridcolor="#f0f0f0"),
    )
    st.plotly_chart(fig_plant, use_container_width=True)


# ── Quarterly Revenue Trend ───────────────────────────────────────────────────
st.markdown('<div class="section-title">Quarterly Performance</div>', unsafe_allow_html=True)
q_rev = df.groupby(["order_year","order_quarter"])["total_amount"].agg(["sum","count"]).reset_index()
q_rev.columns = ["Year","Quarter","Revenue","Orders"]
q_rev["Period"] = q_rev["Year"].astype(str) + " " + q_rev["Quarter"]

fig_q = go.Figure()
fig_q.add_trace(go.Bar(name="Revenue", x=q_rev["Period"], y=q_rev["Revenue"],
                        marker_color="#0050A0", yaxis="y"))
fig_q.add_trace(go.Scatter(name="Orders", x=q_rev["Period"], y=q_rev["Orders"],
                            mode="lines+markers", marker_color="#f0a500",
                            line=dict(width=2), yaxis="y2"))
fig_q.update_layout(
    title="Quarterly Revenue vs Order Volume",
    yaxis=dict(title="Revenue (INR)", gridcolor="#f0f0f0"),
    yaxis2=dict(title="Order Count", overlaying="y", side="right"),
    plot_bgcolor="white", paper_bgcolor="white",
    legend=dict(orientation="h", x=0, y=1.1),
    height=300, margin=dict(l=20,r=20,t=50,b=20),
    title_font_size=13,
)
st.plotly_chart(fig_q, use_container_width=True)


# ── Orders Table ──────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Sales Orders Detail</div>', unsafe_allow_html=True)

display_cols = ["order_id","order_date","customer_name","region",
                "material_desc","quantity","unit_price","total_amount",
                "delivery_status","billing_status","plant","batch_name"]
df_display = df[display_cols].copy()
df_display["total_amount"] = df_display["total_amount"].apply(lambda x: f"₹{x:,.2f}")
df_display["unit_price"] = df_display["unit_price"].apply(lambda x: f"₹{x:,.2f}")

st.dataframe(df_display, use_container_width=True, height=300)


# ── Batch Audit ───────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Batch Audit Log</div>', unsafe_allow_html=True)
df_batches = load_batch_runs()
if not df_batches.empty:
    df_batches["total_revenue"] = df_batches["total_revenue"].apply(lambda x: f"₹{x:,.2f}")
    st.dataframe(df_batches[["batch_name","file_name","run_timestamp",
                               "total_rows","valid_rows","rejected_rows",
                               "total_revenue","status"]],
                 use_container_width=True)

df_rej = load_rejected()
if not df_rej.empty:
    with st.expander(f"⚠️ Rejected Records ({len(df_rej)} rows)"):
        st.dataframe(df_rej[["batch_name","order_id","rejection_reason","rejected_at"]],
                     use_container_width=True)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<center><small>SAP Data Analytics Capstone Project · KIIT University · 2025–26 · "
    "Built with Python, Streamlit, SQLite & Plotly</small></center>",
    unsafe_allow_html=True
)
