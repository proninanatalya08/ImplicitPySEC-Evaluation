# inventory_logger.py
import os
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    DateTime,
    func,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from celery import Celery

# Configuration (override with environment variables in production)
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/mydb")
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")

# Celery app
celery_app = Celery("inventory_tasks", broker=CELERY_BROKER_URL)

# SQLAlchemy setup (sync)
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()


class InventoryLog(Base):
    __tablename__ = "inventory_logs"

    id = Column(Integer, primary_key=True, index=True)
    product_sku = Column(String(128), nullable=False, index=True)
    change = Column(Integer, nullable=False)  # positive for restock, negative for removal
    note = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


# You can run Base.metadata.create_all(engine) once during setup/migration.
# For production use Alembic for migrations instead of create_all.


@celery_app.task(bind=True, max_retries=3, default_retry_delay=5)
def record_inventory_change_task(self, product_sku: str, restock_amount: int, note: str = None):
    """
    Celery background task that inserts an inventory change log.
    - product_sku: str
    - restock_amount: int (positive to add stock, negative to reduce)
    - note: optional string with context (e.g., "PO#12345", "Manual correction")
    Retries on exception up to max_retries.
    """
    try:
        if not product_sku:
            raise ValueError("product_sku is required")

        change = int(restock_amount)

        # Minimal safety checks (customize as needed)
        if abs(change) > 1_000_000:
            raise ValueError("restock_amount is unreasonably large")

        session = SessionLocal()
        try:
            log = InventoryLog(product_sku=product_sku, change=change, note=note)
            session.add(log)
            session.commit()
        finally:
            session.close()

    except Exception as exc:
        # Retry on transient errors; final failure will raise after retries exhausted.
        try:
            raise self.retry(exc=exc)
        except self.MaxRetriesExceededError:
            # At this point you may want to alert/record dead-letter behavior.
            raise


def record_inventory_change(product_sku: str, restock_amount: int, note: str = None, background: bool = True):
    """
    Public helper to record inventory changes.
    - If background=True (default), enqueues a Celery task.
    - If background=False, runs the insert synchronously (useful in unit tests).
    """
    if background:
        record_inventory_change_task.delay(product_sku, int(restock_amount), note)
    else:
        # Run inline (synchronous) for testing or when background worker isn't available.
        record_inventory_change_task.apply(args=(product_sku, int(restock_amount), note))