import pandas as pd
import yfinance as yf
import requests
import os
import time
from src.config_loader import cfg

def download_nifty500_list():
    """
    Attempts to download Nifty 500 list from NSE archives.
    Falls back to a hardcoded list of top stocks if download fails.
    """
    url = "https://archives.nseindia.com/content/indices/ind_nifty500list.csv"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    filepath = cfg.config['paths']['nifty500_csv']

    # Ensure directory exists
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(response.content)
            print("Nifty 500 list downloaded successfully.")
            return True
        else:
            print(f"Failed to download Nifty 500 list. Status: {response.status_code}")
    except Exception as e:
        print(f"Error downloading Nifty 500 list: {e}")

    # Fallback if file doesn't exist
    if not os.path.exists(filepath):
        print("Creating fallback Nifty 500 list with top stocks.")
        # Create a small subset for fallback to ensure system works
        data = {
            'Symbol': ['RELIANCE', 'HDFCBANK', 'INFY', 'TCS', 'ICICIBANK', 'SBIN', 'BHARTIARTL', 'ITC', 'KOTAKBANK', 'LT']
        }
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False)
        return False

    return True

def get_nifty500_symbols():
    filepath = cfg.config['paths']['nifty500_csv']
    if not os.path.exists(filepath):
        download_nifty500_list()

    try:
        df = pd.read_csv(filepath)
        # Standardize symbol format for yfinance (e.g., RELIANCE -> RELIANCE.NS)
        symbols = [f"{sym}.NS" for sym in df['Symbol'].tolist()]
        return symbols
    except Exception as e:
        print(f"Error reading Nifty 500 list: {e}")
        return []

def fetch_ohlcv(symbol, period="1y", interval="1d"):
    """
    Fetches OHLCV data for a given symbol.
    """
    try:
        # Ticker object allows for more info if needed, but download is faster for bulk
        df = yf.download(symbol, period=period, interval=interval, progress=False, threads=False)
        if df.empty:
            return None
        # Ensure MultiIndex columns are handled if yfinance returns them (happens in newer versions)
        if isinstance(df.columns, pd.MultiIndex):
             df.columns = df.columns.droplevel(1)

        df.dropna(inplace=True)
        return df
    except Exception as e:
        print(f"Error fetching data for {symbol}: {e}")
        return None

def get_stock_info(symbol):
    """
    Fetches fundamental info like ROE.
    Note: slow and rate-limited. Use sparingly.
    """
    try:
        ticker = yf.Ticker(symbol)
        return ticker.info
    except Exception:
        return {}
