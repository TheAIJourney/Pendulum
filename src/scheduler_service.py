from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from src.screener import run_screener
from src.strategies import run_setup_scanner
from src.executor import run_executor
from datetime import datetime
import pytz

def start_scheduler():
    scheduler = BlockingScheduler(timezone=pytz.timezone('Asia/Kolkata'))

    print("Initializing Scheduler...")

    # 1. Watchlist Builder (Daily at 3:30 PM IST)
    scheduler.add_job(
        run_screener,
        CronTrigger(hour=15, minute=30),
        id='screener_job',
        name='Daily Screener'
    )

    # 2. Setup Scanner (End of Day, e.g., 6:00 PM IST)
    scheduler.add_job(
        run_setup_scanner,
        CronTrigger(hour=18, minute=0),
        id='scanner_job',
        name='Setup Scanner'
    )

    # 3. Executor (Every 15 minutes during market hours 9:15 - 15:30)
    # Using a simple interval for MVP, in prod can be more specific with Cron
    scheduler.add_job(
        run_executor,
        IntervalTrigger(minutes=15),
        id='executor_job',
        name='Trade Executor'
    )

    print("Scheduler started. Press Ctrl+C to exit.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        pass

if __name__ == "__main__":
    start_scheduler()
