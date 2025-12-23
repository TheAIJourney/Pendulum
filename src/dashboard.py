import streamlit as st
import pandas as pd
from src.database import get_engine
from src.config_loader import cfg

st.set_page_config(page_title="Swing Trading Bot", layout="wide")

st.title("Swing Trading Bot Dashboard")

# Connect to DB
engine = get_engine()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["Watchlist", "Active Positions", "Trade History", "Logs"])

with tab1:
    st.header("Daily Watchlist")
    try:
        # Load latest watchlist
        query = "SELECT * FROM watchlist ORDER BY date DESC, symbol ASC"
        df_wl = pd.read_sql(query, engine)
        if not df_wl.empty:
            st.dataframe(df_wl)
        else:
            st.info("No stocks in watchlist yet.")
    except Exception as e:
        st.error(f"Error loading watchlist: {e}")

with tab2:
    st.header("Active Positions")
    try:
        df_pos = pd.read_sql("SELECT * FROM portfolio", engine)
        if not df_pos.empty:
            st.dataframe(df_pos)

            total_pnl = df_pos['unrealized_pnl'].sum()
            st.metric("Total Unrealized PnL", f"₹{total_pnl:.2f}")
        else:
            st.info("No active positions.")
    except Exception as e:
        st.error(f"Error loading positions: {e}")

with tab3:
    st.header("Trade History")
    try:
        df_trades = pd.read_sql("SELECT * FROM trades ORDER BY entry_date DESC", engine)
        if not df_trades.empty:
            st.dataframe(df_trades)
        else:
            st.info("No trades executed yet.")
    except Exception as e:
        st.error(f"Error loading trades: {e}")

with tab4:
    st.header("System Logs")
    try:
        df_logs = pd.read_sql("SELECT * FROM logs ORDER BY timestamp DESC LIMIT 100", engine)
        if not df_logs.empty:
            st.dataframe(df_logs)
        else:
            st.info("No logs available.")
    except Exception as e:
        st.error(f"Error loading logs: {e}")

# Sidebar Info
st.sidebar.title("Bot Status")
st.sidebar.info(f"Mode: {'Paper Trading' if cfg.is_paper_trading else 'Live'}")
st.sidebar.info(f"Account Size: ₹{cfg.account_size}")
