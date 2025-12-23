import pandas as pd
from src.indicators import add_indicators
from src.database import get_session, Watchlist, Signal
from src.data_loader import fetch_ohlcv
from src.config_loader import cfg
from datetime import datetime

def check_pullback(df):
    """
    Pullback Strategy:
    - Price at 50-SMA (within 2% range)
    - RSI 40-55
    - Bullish Candle (Close > Open)
    - Volume Spike > 1.5x avg
    """
    row = df.iloc[-1]
    prev_row = df.iloc[-2]

    sma50 = row['SMA_50']
    close = row['Close']

    # Near 50 SMA (within 2%)
    if not (0.98 * sma50 <= close <= 1.02 * sma50):
        return None

    # RSI 40-55
    if not (40 <= row['RSI_14'] <= 55):
        return None

    # Bullish Candle
    if row['Close'] <= row['Open']:
        return None

    # Volume Spike > 1.5x avg
    avg_vol = df['Volume'].iloc[-6:-1].mean()
    if row['Volume'] <= 1.5 * avg_vol:
        return None

    return {
        'type': 'LONG_SETUP',
        'setup': 'Pullback',
        'entry': row['High'], # Enter above high
        'sl': row['Low'] * 0.98, # 2% below low
        'target': row['High'] + 2 * (row['High'] - row['Low'] * 0.98) # 1:2 Risk Reward approx
    }

def check_breakout(df):
    """
    Breakout Strategy:
    - Price breaks above 20-day high (resistance proxy)
    - Volume > 2x avg
    """
    row = df.iloc[-1]

    # 20 Day High (Resistance Proxy)
    # We look at the max high of previous 20 days (excluding today)
    recent_high = df['High'].iloc[-22:-2].max()

    if row['Close'] <= recent_high:
        return None

    # Volume > 2x avg
    avg_vol = df['Volume'].iloc[-22:-2].mean()
    if row['Volume'] <= 2.0 * avg_vol:
        return None

    return {
        'type': 'LONG_SETUP',
        'setup': 'Breakout',
        'entry': row['High'],
        'sl': recent_high * 0.95, # 5% below breakout point
        'target': row['High'] * 1.10 # Target 10% move? Or R:R
    }

def check_reversal(df):
    """
    Reversal Strategy:
    - RSI Divergence (simplified: RSI < 30 recently, now crossing up)
    - MACD Crossover
    """
    row = df.iloc[-1]
    prev_row = df.iloc[-2]

    # MACD Crossover (MACD line crosses above Signal line)
    # MACD_12_26_9 is the MACD line, MACDs_12_26_9 is the Signal line
    if not (prev_row['MACD_12_26_9'] < prev_row['MACDs_12_26_9'] and
            row['MACD_12_26_9'] > row['MACDs_12_26_9']):
        return None

    # RSI recently oversold (< 40)
    min_rsi_last_5 = df['RSI_14'].iloc[-6:-1].min()
    if min_rsi_last_5 > 40:
        return None

    return {
        'type': 'LONG_SETUP',
        'setup': 'Reversal',
        'entry': row['High'],
        'sl': df['Low'].iloc[-5:].min(), # Recent low
        'target': row['High'] * 1.05 # Conservative target
    }

def run_setup_scanner():
    print("Running Setup Scanner...")
    session = get_session()

    # Get today's watchlist
    today_str = datetime.now().strftime("%Y-%m-%d")
    watchlist = session.query(Watchlist).filter(Watchlist.date == today_str).all()

    if not watchlist:
        # Fallback to verify logic if watchlist is empty (e.g. during testing)
        print("No stocks in watchlist for today. Checking all if debug.")

    for item in watchlist:
        symbol = item.symbol
        try:
            df = fetch_ohlcv(symbol)
            if df is None: continue

            df = add_indicators(df)

            # Check Strategies
            setup = check_pullback(df)
            if not setup:
                setup = check_breakout(df)
            if not setup:
                setup = check_reversal(df)

            if setup:
                print(f"Signal Found: {symbol} - {setup['setup']}")

                # Calculate R:R target if not set
                if 'target' not in setup:
                     risk = setup['entry'] - setup['sl']
                     setup['target'] = setup['entry'] + (2 * risk)

                signal = Signal(
                    symbol=symbol,
                    signal_type=setup['type'],
                    setup_type=setup['setup'],
                    entry_price=setup['entry'],
                    stop_loss=setup['sl'],
                    target=setup['target'],
                    status='PENDING'
                )
                session.add(signal)

        except Exception as e:
            print(f"Error scanning {symbol}: {e}")

    session.commit()
    print("Setup Scanner Complete.")

if __name__ == "__main__":
    run_setup_scanner()
