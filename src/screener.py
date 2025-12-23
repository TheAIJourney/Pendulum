import pandas as pd
import pandas_ta as ta
from src.data_loader import fetch_ohlcv, get_nifty500_symbols
from src.config_loader import cfg
from src.database import get_session, Watchlist
from datetime import datetime

def run_screener():
    print("Starting Screener...")
    symbols = get_nifty500_symbols()
    session = get_session()

    # Clean old watchlist for today if exists
    today_str = datetime.now().strftime("%Y-%m-%d")
    # session.query(Watchlist).filter(Watchlist.date == today_str).delete() # Optional: keep history or clear

    filtered_stocks = []

    # Fetch Nifty index for Relative Strength
    nifty_df = fetch_ohlcv("^NSEI", period="1y")
    if nifty_df is None or nifty_df.empty:
        print("Could not fetch Nifty data. Skipping Relative Strength check.")

    # Process in batches or one by one. One by one is safer for rate limits, though slower.
    for symbol in symbols:
        try:
            df = fetch_ohlcv(symbol, period="1y")
            if df is None or len(df) < 200:
                continue

            # 1. Price > 500
            close_price = df['Close'].iloc[-1]
            if close_price < cfg.get_filter_config()['min_price']:
                continue

            # 2. Volume > 500k
            # Using average volume of last 5 days to smooth out
            avg_vol = df['Volume'].tail(5).mean()
            if avg_vol < cfg.get_filter_config()['min_volume']:
                continue

            # Calculate Indicators
            df.ta.sma(length=50, append=True)
            df.ta.sma(length=200, append=True)
            df.ta.rsi(length=14, append=True)
            df.ta.atr(length=14, append=True)

            # 3. SMA Alignment: Close > 50 SMA > 200 SMA
            sma50 = df['SMA_50'].iloc[-1]
            sma200 = df['SMA_200'].iloc[-1]

            if not (close_price > sma50 and sma50 > sma200):
                continue

            # 4. RSI 40-70
            rsi = df['RSI_14'].iloc[-1]
            if not (cfg.get_filter_config()['rsi_min'] <= rsi <= cfg.get_filter_config()['rsi_max']):
                continue

            # 5. ATR% 2-5%
            atr = df['ATRr_14'].iloc[-1]
            atr_pct = (atr / close_price) * 100
            if not (cfg.get_filter_config()['atr_min_percent'] <= atr_pct <= cfg.get_filter_config()['atr_max_percent']):
                continue

            # 6. Relative Strength vs Nifty > 1 (Simple logic: Stock % change > Nifty % change over last 3 months ~60 days)
            if nifty_df is not None:
                stock_ret = (close_price - df['Close'].iloc[-60]) / df['Close'].iloc[-60]
                nifty_ret = (nifty_df['Close'].iloc[-1] - nifty_df['Close'].iloc[-60]) / nifty_df['Close'].iloc[-60]
                if stock_ret <= nifty_ret:
                    continue

            # 7. ROE > 15% (This is slow, so we check it last or skip for now to speed up MVP)
            # info = get_stock_info(symbol)
            # if info.get('returnOnEquity', 0) < 0.15:
            #     continue

            print(f"Found match: {symbol}")

            # Add to DB
            wl_item = Watchlist(
                symbol=symbol,
                date=today_str,
                close_price=close_price,
                volume=int(avg_vol),
                atr_percent=atr_pct,
                rsi=rsi,
                reason="Screener Match"
            )
            session.add(wl_item)
            filtered_stocks.append(symbol)

            # Limit to 20 stocks
            if len(filtered_stocks) >= 20:
                break

        except Exception as e:
            print(f"Error processing {symbol}: {e}")
            continue

    session.commit()
    print(f"Screener finished. Found {len(filtered_stocks)} stocks.")
    return filtered_stocks

if __name__ == "__main__":
    from src.database import init_db
    init_db()
    run_screener()
