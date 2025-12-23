from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from src.config_loader import cfg

Base = declarative_base()

class Watchlist(Base):
    __tablename__ = 'watchlist'
    id = Column(Integer, primary_key=True)
    symbol = Column(String, nullable=False)
    date = Column(String, default=datetime.now().strftime("%Y-%m-%d"))
    close_price = Column(Float)
    volume = Column(Integer)
    atr_percent = Column(Float)
    rsi = Column(Float)
    reason = Column(String)  # e.g., "Screener Match"

class Signal(Base):
    __tablename__ = 'signals'
    id = Column(Integer, primary_key=True)
    symbol = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    signal_type = Column(String) # LONG_SETUP or SHORT_SETUP
    setup_type = Column(String) # Pullback, Breakout, Reversal
    entry_price = Column(Float)
    stop_loss = Column(Float)
    target = Column(Float)
    status = Column(String, default='PENDING') # PENDING, TRIGGERED, EXPIRED

class Trade(Base):
    __tablename__ = 'trades'
    id = Column(Integer, primary_key=True)
    symbol = Column(String, nullable=False)
    entry_date = Column(DateTime)
    exit_date = Column(DateTime, nullable=True)
    entry_price = Column(Float)
    exit_price = Column(Float, nullable=True)
    quantity = Column(Integer)
    pnl = Column(Float, default=0.0)
    status = Column(String) # OPEN, CLOSED
    strategy = Column(String)

class Portfolio(Base):
    __tablename__ = 'portfolio'
    id = Column(Integer, primary_key=True)
    symbol = Column(String, unique=True, nullable=False)
    quantity = Column(Integer)
    avg_price = Column(Float)
    current_price = Column(Float) # Last updated price
    unrealized_pnl = Column(Float)
    stop_loss = Column(Float)
    target = Column(Float)
    trailing_sl = Column(Boolean, default=False)
    entry_date = Column(DateTime)

class Log(Base):
    __tablename__ = 'logs'
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.now)
    level = Column(String)
    message = Column(Text)

def get_engine():
    db_path = cfg.db_path
    # Ensure directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    return create_engine(f'sqlite:///{db_path}')

def init_db():
    engine = get_engine()
    Base.metadata.create_all(engine)

Session = sessionmaker(bind=get_engine())

def get_session():
    return Session()
