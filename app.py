import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------
# Streamlit page config
# -----------------------------
st.set_page_config(page_title="🍨 Sundae Box — Marketing KPI Dashboard", layout="wide")

PALETTE = {
    'bg': '#FFF8F0',
    'card': '#FFF1E6',
    'accent': '#FF7AB6',
    'accent2': '#FFD166',
    'accent3': '#A0E7E5',
    'text': '#3A2E39'
}

st.markdown(
    f"""
    <style>
        body {{ background-color: {PALETTE['bg']}; }}
        .block-container {{ padding-top: 1rem; padding-bottom: 1rem; }}
        h1, h2, h3, h4, h5, h6 {{ color: {PALETTE['text']}; }}
    </style>
    """,
    unsafe_allow_html=True
)

st.title("🍨 Sundae Box — Marketing KPI Dashboard")
st.caption("Bright & playful interactive dashboard with CSV upload support.")

# -----------------------------
# File upload
# -----------------------------
uploaded_file = st.sidebar.file_uploader("Upload CSV file (optional)", type=["csv"])
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file, parse_dates=['date'])
    # Ensure necessary columns exist
    required_cols = ['date','sundae_sales','loyalty_signups','scoupons','instagram_followers']
    missing_cols = [c for c in required_cols if c not in df.columns]
    if missing_cols:
        st.error(f"Uploaded file is missing required columns: {', '.join(missing_cols)}")
        st.stop()
else:
    # Dummy data generation
    end = pd.Timestamp.today().normalize().replace(day=1) + pd.offsets.MonthEnd(0)
    periods = 30
    dates = pd.date_range(end=end, periods=periods, freq='M')

    np.random.seed(42)
    base_sales = np.linspace(800, 1500, periods)
    seasonality = 150 * np.sin(np.linspace(0, 3 * np.pi, periods))
    noise = np.random.normal(0, 80, periods)
    sunda e_sales = (base_sales + seasonality + noise).astype(int)

    base_signups = np.linspace(50, 140, periods)
    signup_noise = np.random.normal(0, 8, periods)
    loyalty_signups = (base_signups + signup_noise).astype(int)

    scoupons = (np.clip(np.random.poisson(120, periods) + 20 * np.sin(np.linspace(0, 6, periods)), 20, None)).astype(int)
    followers = (5000 + np.cumsum(np.abs(np.random.normal(60, 25, periods))).astype(int))

    df = pd.DataFrame({
        'date': dates,
        'month': dates.strftime('%Y-%m'),
        'sundae_sales': sunda e_sales,
        'loyalty_signups': loyalty_signups,
        'scoupons': scoupons,
        'instagram_followers': followers
    })

# Derived KPI
PRICE_PER_BOX = 9.5
df['revenue_est'] = df['sundae_sales'] * PRICE_PER_BOX

# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.header("Filter Data")
min_date, max_date = df['date'].min(), df['date'].max()
start_date, end_date = st.sidebar.slider(
    "Select Date Range",
    min_value=min_date.to_pydatetime(),
    max_value=max_date.to_pydatetime(),
    value=(min_date.to_pydatetime(), max_date.to_pydatetime())
)

mask = (df['date'] >= pd.to_datetime(start_date)) & (df['date'] <= pd.to_datetime(end_date))
dff = df.loc[mask]

# -----------------------------
# KPI cards
# -----------------------------
total_sales = int(dff['sundae_sales'].sum())
total_revenue = float(dff['revenue_est'].sum())
total_signups = int(dff['loyalty_signups'].sum())
total_scoupons = int(dff['scoupons'].sum())
latest_followers = int(dff['instagram_followers'].iloc[-1])

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Sundae Boxes", f"{total_sales:,}")
col2.metric("Estimated Revenue", f"${total_revenue:,.0f}")
col3.metric("Loyalty Sign-ups", f"{total_signups:,}")
col4.metric("Scoupons Given", f"{total_scoupons:,}")
col5.metric("Instagram Followers", f"{latest_followers:,}")

# -----------------------------
# Tabs
# -----------------------------
tabs = st.tabs(["Overview", "Sales", "Loyalty", "Promotions", "Social"])

with tabs[0]:
    st.subheader("📊 Overview")
    c1, c2 = st.columns(2)
    with c1:
        fig_sales = px.bar(dff, x='date', y='sundae_sales', title='Sundae Box Sales by Month', color_discrete_sequence=[PALETTE['accent']])
        st.plotly_chart(fig_sales, use_container_width=True)
    with c2:
        fig_signups = px.line(dff, x='date', y='loyalty_signups', title='Loyalty Sign-ups', markers=True, color_discrete_sequence=[PALETTE['accent3']])
        st.plotly_chart(fig_signups, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig_scoupons = px.bar(dff, x='date', y='scoupons', title='Scoupons Given Out', color_discrete_sequence=[PALETTE['accent2']])
        st.plotly_chart(fig_scoupons, use_container_width=True)
    with c4:
        fig_followers = px.line(dff, x='date', y='instagram_followers', title='Instagram Followers', markers=True, color_discrete_sequence=[PALETTE['accent']])
        st.plotly_chart(fig_followers, use_container_width=True)

with tabs[1]:
    st.subheader("🍧 Sales")
    fig_sales = px.line(dff, x='date', y='sundae_sales', markers=True, title='Sundae Box Sales Trend', color_discrete_sequence=[PALETTE['accent']])
    fig_revenue = px.bar(dff, x='date', y='revenue_est', title='Estimated Revenue by Month', color_discrete_sequence=[PALETTE['accent3']])
    st.plotly_chart(fig_sales, use_container_width=True)
    st.plotly_chart(fig_revenue, use_container_width=True)

with tabs[2]:
    st.subheader("🎁 Loyalty Program")
    fig = px.area(dff, x='date', y='loyalty_signups', title='Monthly Sign-ups', color_discrete_sequence=[PALETTE['accent2']])
    fig_cum = px.line(dff.assign(cum_signups=dff['loyalty_signups'].cumsum()), x='date', y='cum_signups', title='Cumulative Sign-ups', color_discrete_sequence=[PALETTE['accent']])
    st.plotly_chart(fig, use_container_width=True)
    st.plotly_chart(fig_cum, use_container_width=True)

with tabs[3]:
    st.subheader("🎟️ Promotions")
    fig = px.bar(dff, x='date', y='scoupons', title='Scoupons Given Out (Monthly)', color_discrete_sequence=[PALETTE['accent']])
    fig_rate = px.line(dff, x='date', y=(dff['scoupons'] / dff['sundae_sales']).fillna(0), title='Scoupons per Sundae Box', color_discrete_sequence=[PALETTE['accent3']])
    st.plotly_chart(fig, use_container_width=True)
    st.plotly_chart(fig_rate, use_container_width=True)

with tabs[4]:
    st.subheader("📱 Social Media")
    fig = px.line(dff, x='date', y='instagram_followers', title='Instagram Followers Growth', markers=True, color_discrete_sequence=[PALETTE['accent']])
    fig_growth = px.bar(dff.assign(growth=dff['instagram_followers'].diff().fillna(0)), x='date', y='growth', title='Monthly Follower Growth', color_discrete_sequence=[PALETTE['accent2']])
    st.plotly_chart(fig, use_container_width=True)
    st.plotly_chart(fig_growth, use_container_width=True)

st.markdown("---")
st.caption("Created with ❤️ using Streamlit & Plotly | Supports uploaded CSV or dummy data.")
