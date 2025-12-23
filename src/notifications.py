import requests
from src.config_loader import cfg

def send_telegram_message(message):
    token = cfg.telegram_token
    chat_id = cfg.telegram_chat_id

    if token == "YOUR_BOT_TOKEN" or chat_id == "YOUR_CHAT_ID":
        print(f"[Notifications] Telegram not configured. Message: {message}")
        return

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message
    }

    try:
        response = requests.post(url, json=payload, timeout=5)
        if response.status_code != 200:
            print(f"[Notifications] Failed to send Telegram message: {response.text}")
    except Exception as e:
        print(f"[Notifications] Error sending Telegram message: {e}")

def notify_signal(signal):
    msg = f"🔔 NEW SIGNAL: {signal.signal_type}\n\n" \
          f"Stock: {signal.symbol}\n" \
          f"Setup: {signal.setup_type}\n" \
          f"Entry: {signal.entry_price:.2f}\n" \
          f"SL: {signal.stop_loss:.2f}\n" \
          f"Target: {signal.target:.2f}"
    send_telegram_message(msg)

def notify_trade(trade):
    msg = f"🚀 TRADE EXECUTED: {trade.status}\n\n" \
          f"Stock: {trade.symbol}\n" \
          f"Price: {trade.entry_price:.2f}\n" \
          f"Qty: {trade.quantity}"
    send_telegram_message(msg)
