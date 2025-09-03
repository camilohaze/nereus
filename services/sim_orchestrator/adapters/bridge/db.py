
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Text
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime
from .settings import SETTINGS
engine = create_engine(SETTINGS.db_url, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()
class Job(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True, index=True)
    real_id = Column(String, index=True)
    state = Column(String, index=True)
    note = Column(Text, default="")
    artifact_dir = Column(String)
    idempotency_key = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, index=True)
