import streamlit as st
import pandas as pd
import requests

# Page setup for premium dashboard look
st.set_page_config(layout="wide", page_title="Quantum Stock Suite", page_icon="📈")

# Custom UI styling injection for clean card layout blocks
st.markdown("""
    <style>
    .metric-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #4CAF50;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
    }
    </style>
""", unsafe_allow_html=True)

st.title("⚡ Premium Live Portfolio Terminal")
st.markdown("Manage, evaluate, and scale your active market assets with real-time analytics updates.")

BACKEND_URL = "http://127.0.0.1:8000/portfolio"

# --- SIDEBAR INTERACTIVE FORM CONTROL ---
st.sidebar.header("🕹️ Position Terminal Controls")

with st.sidebar.expander("➕ Add / Edit Asset Position", expanded=True):
    with st.form("add_stock_form", clear_on_submit=True):
        new_ticker = st.text_input("Stock Ticker Symbol", placeholder="e.g. NVDA, AMD").strip().upper()
        new_shares = st.number_input("Number of Shares", min_value=0.0, step=1.0)
        new_price = st.number_input("Average Buy Price ($)", min_value=0.0, step=0.1)
        submit_btn = st.form_submit_button("Commit Position to Pipeline")

        if submit_btn:
            if new_ticker:
                payload = {"ticker": new_ticker, "shares": new_shares, "avg_price": new_price}
                res = requests.post(f"{BACKEND_URL}/add", json=payload)
                if res.status_code == 200:
                    st.success(f"Asset {new_ticker} locked into cluster memory!")
                    st.rerun()
                else:
                    st.error(res.json().get("detail", "Error handling pipeline request."))
            else:
                st.warning("Please type a valid asset Ticker configuration.")

with st.sidebar.expander("🗑️ Liquidate Asset Position", expanded=False):
    delete_ticker = st.text_input("Ticker to Liquidate", placeholder="e.g. TSLA").strip().upper()
    if st.button("Purge Position From Record", type="primary"):
        if delete_ticker:
            res = requests.delete(f"{BACKEND_URL}/delete/{delete_ticker}")
            if res.status_code == 200:
                st.success(f"Purged {delete_ticker} records.")
                st.rerun()
            else:
                st.error("Asset target not identified in system database memory.")

# --- MAIN DASHBOARD FLOW ---
try:
    response = requests.get(BACKEND_URL)
    if response.status_code == 200:
        data = response.json()
        summary = data["summary"]
        holdings = data["holdings"]

        if not holdings:
            st.info(
                "🚨 Your tracking database state is empty. Use the sidebar controller panel to upload asset records.")
        else:
            df = pd.DataFrame(holdings)

            # --- TOP LEVEL ANALYTIC BLOCKS ---
            m_col1, m_col2, m_col3 = st.columns(3)
            with m_col1:
                st.metric("Total Base Principal", f"${summary['total_invested']:,}")
            with m_col2:
                st.metric("Current Market Evaluation", f"${summary['total_value']:,}")
            with m_col3:
                pl_val = summary['total_profit_loss']
                prefix = "+" if pl_val >= 0 else ""
                st.metric(
                    label="Aggregated Return (P&L)",
                    value=f"{prefix}${pl_val:,}",
                    delta=f"{summary['total_p_l_pct']:.2f}%"
                )

            st.markdown("---")

            # --- SEARCH INTERACTION UTILITY ---
            st.subheader("📋 Active Holdings Ledger")
            search_query = st.text_input("🔍 Quick Ledger Filter Lookup",
                                         placeholder="Type a ticker symbol to narrow metrics down...").strip().upper()

            if search_query:
                df = df[df['Ticker'].str.contains(search_query)]

            # Interactive Grid View
            st.dataframe(
                df.style.background_gradient(cmap="Greens", subset=["P&L %"])
                .format({"Avg Purchase Price": "${:.2f}", "Live Price": "${:.2f}", "Total Invested": "${:.2f}",
                         "Current Value": "${:.2f}", "Profit / Loss": "${:.2f}"}),
                use_container_width=True,
                hide_index=True
            )

            st.markdown("---")

            # --- CHARTS AND ANALYTICS SECTIONS ---
            st.subheader("📊 Dynamic Asset Matrix Modeling")
            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                st.write("### Valuation Weight Distribution Allocation")
                # Interactive pie/donut alternative mapping layout
                st.bar_chart(df.set_index("Ticker")["Current Value"], color="#4CAF50")

            with chart_col2:
                st.write("### Performance Growth Matrix Delta Profile")
                st.bar_chart(df.set_index("Ticker")["Profit / Loss"], color="#FF5722")

    else:
        st.error("System failed to query asset infrastructure data fields.")

except requests.exceptions.ConnectionError:
    st.error(
        "🔌 Connectivity error detected. Establish network connection to port 8000 via local FastAPI loop instance.")