import backtrader as bt
import pandas as pd
from src.data_loader import fetch_ohlcv
from src.indicators import add_indicators

class SwingStrategy(bt.Strategy):
    params = (
        ('stop_loss_pct', 0.05),
        ('target_pct', 0.10),
    )

    def log(self, txt, dt=None):
        dt = dt or self.datas[0].datetime.date(0)
        print(f'{dt.isoformat()}, {txt}')

    def __init__(self):
        self.dataclose = self.datas[0].close
        self.order = None
        self.buyprice = None
        self.buycomm = None

        # Indicators
        self.sma50 = bt.indicators.SimpleMovingAverage(self.datas[0], period=50)
        self.sma200 = bt.indicators.SimpleMovingAverage(self.datas[0], period=200)
        self.rsi = bt.indicators.RSI(self.datas[0], period=14)

    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            return

        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f'BUY EXECUTED, Price: {order.executed.price:.2f}, Cost: {order.executed.value:.2f}, Comm: {order.executed.comm:.2f}')
                self.buyprice = order.executed.price
                self.buycomm = order.executed.comm
            else:
                self.log(f'SELL EXECUTED, Price: {order.executed.price:.2f}, Cost: {order.executed.value:.2f}, Comm: {order.executed.comm:.2f}')

            self.bar_executed = len(self)

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Order Canceled/Margin/Rejected')

        self.order = None

    def notify_trade(self, trade):
        if not trade.isclosed:
            return

        self.log(f'OPERATION PROFIT, GROSS {trade.pnl:.2f}, NET {trade.pnlcomm:.2f}')

    def next(self):
        if self.order:
            return

        # Simple Logic for Backtest demo: Pullback to 50 SMA
        if not self.position:
            if self.dataclose[0] > self.sma50[0] and self.dataclose[0] > self.sma200[0]:
                # Near SMA 50
                if abs(self.dataclose[0] - self.sma50[0]) / self.sma50[0] < 0.02:
                     if 40 < self.rsi[0] < 60:
                        self.log(f'BUY CREATE, {self.dataclose[0]:.2f}')
                        self.order = self.buy()
        else:
            # Exit Logic
            # Stop Loss
            if self.dataclose[0] < self.buyprice * (1 - self.params.stop_loss_pct):
                self.log(f'SELL CREATE (SL), {self.dataclose[0]:.2f}')
                self.order = self.sell()
            # Target
            elif self.dataclose[0] > self.buyprice * (1 + self.params.target_pct):
                self.log(f'SELL CREATE (Target), {self.dataclose[0]:.2f}')
                self.order = self.sell()
            # Time Exit (simple bar count)
            elif len(self) - self.bar_executed >= 10:
                self.log(f'SELL CREATE (Time), {self.dataclose[0]:.2f}')
                self.order = self.sell()

def run_backtest(symbol="RELIANCE.NS"):
    print(f"Starting Backtest for {symbol}...")
    cerebro = bt.Cerebro()
    cerebro.addstrategy(SwingStrategy)

    # Data
    df = fetch_ohlcv(symbol, period="2y")
    if df is None:
        print("No data for backtest.")
        return

    data = bt.feeds.PandasData(dataname=df)
    cerebro.adddata(data)

    cerebro.broker.setcash(100000.0)
    cerebro.broker.setcommission(commission=0.001) # 0.1%

    print(f'Starting Portfolio Value: {cerebro.broker.getvalue():.2f}')
    cerebro.run()
    print(f'Final Portfolio Value: {cerebro.broker.getvalue():.2f}')

if __name__ == "__main__":
    run_backtest()
