# Automated Swing Trading Bot

A production-ready Python application for automated swing trading on NSE stocks (Nifty 500). It features a daily watchlist builder, technical pattern scanner, paper trading execution engine, and a Streamlit dashboard.

## Features

*   **Watchlist Builder**: Scans Nifty 500 daily (3:30 PM IST) for volume, trend, and volatility criteria.
*   **Setup Scanner**: Detects technical patterns (Pullback, Breakout, Reversal) using `pandas_ta`.
*   **Paper Trading**: Simulates entries and exits with realistic risk management (1% risk/trade, trailing stops).
*   **Backtesting**: Includes a Backtrader module for strategy verification.
*   **Dashboard**: Interactive Streamlit UI to monitor watchlists, active positions, and logs.
*   **Notifications**: Telegram alerts for signals and trades.

## Prerequisites

*   Docker & Docker Compose (Recommended)
*   **OR** Python 3.9+

## Configuration

1.  Open `config/config.yaml`.
2.  Update the **Telegram** settings if you want alerts:
    ```yaml
    telegram:
      bot_token: "YOUR_BOT_TOKEN"
      chat_id: "YOUR_CHAT_ID"
    ```
3.  Adjust risk settings as needed:
    ```yaml
    trading:
      account_size: 100000
      risk_per_trade_percent: 1.0
    ```

## How to Run

### Option 1: Docker (Recommended)

Run the entire system (Trading Bot + Dashboard) as background services:

```bash
docker-compose up --build -d
```

*   **Dashboard**: Open [http://localhost:8501](http://localhost:8501)
*   **Logs**: `docker-compose logs -f`

### Option 2: Manual / Local Python

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run Live Trading Bot**:
    Starts the scheduler (Screener runs at 3:30 PM, Scanner at 6:00 PM, Executor every 15 mins).
    ```bash
    python main.py --live
    ```

3.  **Run Dashboard**:
    In a separate terminal:
    ```bash
    streamlit run src/dashboard.py
    ```

### Other Commands

*   **Run Backtest**:
    Run a simulation on historical data (default: RELIANCE).
    ```bash
    python main.py --backtest
    ```

*   **Run Manual Screener**:
    Force run the daily scan immediately (populates Watchlist).
    ```bash
    python main.py --screener
    ```

*   **Run Manual Setup Scanner**:
    Force run the pattern recognition on the current watchlist.
    ```bash
    python main.py --scanner
    ```

## Project Structure

*   `src/`: Source code.
    *   `screener.py`: Daily filtering logic.
    *   `strategies.py`: Technical analysis patterns.
    *   `executor.py`: Order execution and position management.
    *   `dashboard.py`: Streamlit application.
*   `data/`: Stores SQLite database (`trading.db`) and CSVs.
*   `config/`: Configuration files.
