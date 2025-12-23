from src.database import get_session, Signal, Trade, Portfolio, Log
from src.config_loader import cfg
from src.data_loader import fetch_ohlcv
from datetime import datetime
import pandas as pd

class MockExecutor:
    def __init__(self):
        self.session = get_session()
        self.account_balance = cfg.account_size # This should ideally be persisted

    def log(self, message):
        print(f"[EXECUTOR] {message}")
        log_entry = Log(message=message, level="INFO")
        self.session.add(log_entry)
        self.session.commit()

    def check_entries(self):
        """
        Checks PENDING signals to see if entry conditions are met (e.g. price > entry_price).
        For simplicity in Mock mode, we might enter at Open if signal was generated yesterday.
        """
        pending_signals = self.session.query(Signal).filter(Signal.status == 'PENDING').all()

        for sig in pending_signals:
            # Check if we already have a position
            existing_pos = self.session.query(Portfolio).filter(Portfolio.symbol == sig.symbol).first()
            if existing_pos:
                sig.status = 'SKIPPED'
                continue

            # Get latest price
            df = fetch_ohlcv(sig.symbol, period="5d") # Short period for speed
            if df is None: continue

            current_price = df['Close'].iloc[-1]
            high_price = df['High'].iloc[-1]

            # Entry Logic: If today's high crossed the entry price
            if high_price >= sig.entry_price:
                self.execute_buy(sig, sig.entry_price) # Assume filled at entry price
                sig.status = 'TRIGGERED'

        self.session.commit()

    def execute_buy(self, signal, price):
        # Position Sizing
        risk_per_trade = self.account_balance * (cfg.risk_per_trade_percent / 100)
        price_risk = price - signal.stop_loss

        if price_risk <= 0:
            self.log(f"Invalid SL for {signal.symbol}. Skipping.")
            return

        qty = int(risk_per_trade / price_risk)
        if qty <= 0: qty = 1

        cost = qty * price
        if cost > self.account_balance:
            qty = int(self.account_balance / price)

        if qty == 0:
            self.log(f"Insufficient funds for {signal.symbol}")
            return

        self.log(f"BUY EXECUTION: {signal.symbol} Qty: {qty} @ {price}")

        # Record Trade
        trade = Trade(
            symbol=signal.symbol,
            entry_date=datetime.now(),
            entry_price=price,
            quantity=qty,
            status='OPEN',
            strategy=signal.setup_type
        )
        self.session.add(trade)

        # Update Portfolio
        pf = Portfolio(
            symbol=signal.symbol,
            quantity=qty,
            avg_price=price,
            current_price=price,
            unrealized_pnl=0,
            stop_loss=signal.stop_loss,
            target=signal.target,
            entry_date=datetime.now()
        )
        self.session.add(pf)
        self.session.commit()

    def manage_positions(self):
        """
        Checks open positions for SL/Target hits or Exit criteria.
        """
        positions = self.session.query(Portfolio).all()

        for pos in positions:
             # Need sufficient history for 20-day SMA if trailing SL is active
             df = fetch_ohlcv(pos.symbol, period="3mo")
             if df is None: continue

             current_price = df['Close'].iloc[-1]
             low_price = df['Low'].iloc[-1]
             high_price = df['High'].iloc[-1]

             # Update current status
             pos.current_price = current_price
             pos.unrealized_pnl = (current_price - pos.avg_price) * pos.quantity

             # Check SL
             if low_price <= pos.stop_loss:
                 self.execute_sell(pos, pos.stop_loss, "STOP_LOSS")
                 continue

             # Check Target (Partial Exit logic)
             if not pos.trailing_sl and high_price >= pos.target:
                 # Hit initial target: Sell 50% and enable Trailing SL
                 sell_qty = int(pos.quantity / 2)
                 if sell_qty > 0:
                     self.execute_partial_sell(pos, pos.target, sell_qty, "TARGET_PARTIAL")
                     pos.trailing_sl = True
                     # Update SL to break-even or leave as is? Requirement says "trail rest with 20-day SMA"
                     # We will update SL logic in next check
                 else:
                     # If qty is too small to split, sell all
                     self.execute_sell(pos, pos.target, "TARGET_FULL")
                 continue

             # Trailing SL Logic (20-day SMA)
             if pos.trailing_sl:
                 # Get 20 SMA
                 # Ideally we should have SMA in df, let's calculate if needed or assume df has it from fetch?
                 # fetch_ohlcv doesn't add indicators by default. We need to add it here.
                 import pandas_ta as ta
                 df.ta.sma(length=20, append=True)
                 sma20 = df['SMA_20'].iloc[-1]

                 # If Close below 20 SMA, exit
                 if current_price < sma20:
                     self.execute_sell(pos, current_price, "TRAILING_SL_EXIT")
                     continue

             # Time Exit (10 days)
             days_held = (datetime.now() - pos.entry_date).days
             if days_held >= 10:
                 self.execute_sell(pos, current_price, "TIME_EXIT")
                 continue

        self.session.commit()

    def execute_partial_sell(self, pos, price, quantity, reason):
        self.log(f"PARTIAL SELL: {pos.symbol} Qty: {quantity} @ {price} Reason: {reason}")

        # Record Trade (Partial)
        trade = Trade(
            symbol=pos.symbol,
            entry_date=pos.entry_date, # loosely linking back
            exit_date=datetime.now(),
            entry_price=pos.avg_price,
            exit_price=price,
            quantity=quantity,
            pnl=(price - pos.avg_price) * quantity,
            status='CLOSED',
            strategy='PARTIAL_EXIT'
        )
        self.session.add(trade)

        # Update Portfolio
        pos.quantity -= quantity
        # Avg price stays same
        self.session.commit()

    def execute_sell(self, pos, price, reason):
        self.log(f"SELL EXECUTION: {pos.symbol} @ {price} Reason: {reason}")

        # Update Trade Record
        trade = self.session.query(Trade).filter(
            Trade.symbol == pos.symbol,
            Trade.status == 'OPEN'
        ).first()

        if trade:
            trade.exit_date = datetime.now()
            trade.exit_price = price
            trade.pnl = (price - trade.entry_price) * trade.quantity
            trade.status = 'CLOSED'

        # Remove from Portfolio
        self.session.delete(pos)
        self.session.commit()

def run_executor():
    executor = MockExecutor()
    print("Executor: Checking Entries...")
    executor.check_entries()
    print("Executor: Managing Positions...")
    executor.manage_positions()
    print("Executor: Done.")

if __name__ == "__main__":
    run_executor()
