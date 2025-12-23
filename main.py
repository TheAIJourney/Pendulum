import argparse
import sys
from src.database import init_db

def main():
    parser = argparse.ArgumentParser(description="Swing Trading Bot")
    parser.add_argument('--backtest', action='store_true', help='Run backtest example')
    parser.add_argument('--live', action='store_true', help='Run live trading scheduler')
    parser.add_argument('--screener', action='store_true', help='Run screener immediately')
    parser.add_argument('--scanner', action='store_true', help='Run setup scanner immediately')

    args = parser.parse_args()

    # Initialize DB
    init_db()

    if args.backtest:
        from src.backtester import run_backtest
        run_backtest()
    elif args.live:
        from src.scheduler_service import start_scheduler
        start_scheduler()
    elif args.screener:
        from src.screener import run_screener
        run_screener()
    elif args.scanner:
        from src.strategies import run_setup_scanner
        run_setup_scanner()
    else:
        print("Please specify a mode: --backtest, --live, --screener, or --scanner")
        parser.print_help()

if __name__ == "__main__":
    main()
