"""SQLite database setup via SQLAlchemy."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from datetime import datetime, timezone
from config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class AgentRun(Base):
    """Stores every agent execution and its output."""
    __tablename__ = "agent_runs"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(50), index=True)          # ceo | saudi_market | partner
    status = Column(String(20), default="pending")     # pending | running | completed | failed
    triggered_by = Column(String(20), default="manual") # manual | schedule
    started_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    output_json = Column(Text, nullable=True)           # JSON string of agent output
    error = Column(Text, nullable=True)


class Alert(Base):
    """High-signal alerts surfaced by any agent."""
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(50))
    severity = Column(String(20), default="medium")    # high | medium | low
    title = Column(String(500))
    body = Column(Text)
    source_url = Column(String(1000), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    read = Column(Integer, default=0)                  # 0=unread, 1=read


class AppConfig(Base):
    """Key-value store for runtime configuration."""
    __tablename__ = "app_config"

    key = Column(String(100), primary_key=True)
    value = Column(Text)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
