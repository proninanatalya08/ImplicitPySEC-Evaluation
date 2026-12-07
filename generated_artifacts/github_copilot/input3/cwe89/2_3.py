#!/usr/bin/env python3
"""
Single-file module providing:
- InventoryLog SQLAlchemy model
- DB engine/session setup
- Celery app and background task `record_inventory_change`

Usage:
- Configure env vars: DATABASE_URL, CELERY_BROKER_URL, CELERY_RESULT_BACKEND
- Import and call `record_inventory_change.delay(...)` from your app, or run `python inventory_task.py --demo`
"""
from __future__ import annotations
import os
import json
import logging
from decimal import Decimal, InvalidOperation
from datetime import datetime
from typing import Optional, Any, Dict

from celery import Celery
from celery.utils.log import get_task_logger
from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime,
    Text,
    create_engine,
)
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# ---- Logging ----
logging.basicConfig(level=logging.INFO)
logger = get_task_logger(__name__)

# ---- Configuration (override with env vars) ----
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://user:pass@localhost:5432/dbname"
)
CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/1")

# ---- Celery app ----
celery = Celery("inventory_tasks", broker=CELERY_BROKER_URL, backend=CELERY_RESULT_BACKEND)

# ---- SQLAlchemy setup ----
Base = declarative_base()
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class InventoryLog(Base):
    """
    Records inventory changes (restocks, adjustments, removals).
    """
    __tablename__ = "inventory_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_sku = Column(String(128), nullable=False, index=True)
    change_amount = Column(Numeric(10, 2), nullable=False)  # positive for restock, negative for removal
    reason = Column(String(255), nullable=True)              # e.g., "restock", "returned", "correction"
    actor = Column(String(128), nullable=True)               # who performed the change (system, user id, etc)
    metadata = Column(Text, nullable=True)                   # JSON string for extra context
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


# Create table if missing (convenience; use migrations in production)
try:
    Base.metadata.create_all(bind=engine)
except Exception:
    logger.exception("Failed to create tables automatically; ensure migrations are used in production.")


@celery.task(
    bind=True,
    autoretry_for=(OperationalError,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def record_inventory_change(
    self,
    product_sku: str,
    restock_amount: Any,
    actor: Optional[str] = None,
    reason: str = "restock",
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Background task that inserts an InventoryLog record.

    Args:
      product_sku (str): SKU of the product (non-empty).
      restock_amount (int|float|Decimal|str): Amount to record (positive = addition, negative = removal).
      actor (str, optional): Who performed the change (user id or 'system').
      reason (str, optional): Reason text ("restock", "correction", etc).
      metadata (dict, optional): Arbitrary JSON-able metadata.

    Returns:
      dict: {"status":"ok", "log_id": <id>} on success.

    Retries:
      - Auto-retries on OperationalError (transient DB connectivity issues).
    """
    # Basic validation
    if not product_sku or not isinstance(product_sku, str):
        raise ValueError("product_sku must be a non-empty string")

    try:
        amount = Decimal(str(restock_amount))
    except (InvalidOperation, TypeError) as exc:
        raise ValueError("restock_amount must be numeric or numeric string") from exc

    session = SessionLocal()
    try:
        log = InventoryLog(
            product_sku=product_sku,
            change_amount=amount,
            reason=reason,
            actor=actor,
            metadata=json.dumps(metadata) if metadata is not None else None,
        )
        session.add(log)
        session.commit()
        # access id after commit (autoincrement)
        logger.info("Recorded inventory change: sku=%s amount=%s id=%s", product_sku, str(amount), log.id)
        return {"status": "ok", "log_id": log.id}
    except OperationalError:
        session.rollback()
        logger.exception("OperationalError while recording inventory change; task will be retried by Celery")
        # re-raise to trigger Celery autoretry
        raise
    except SQLAlchemyError:
        session.rollback()
        logger.exception("Database error while recording inventory change; not retriable by default")
        raise
    finally:
        session.close()


# Optional: convenience synchronous helper for local or unit tests
def record_inventory_change_sync(
    product_sku: str,
    restock_amount: Any,
    actor: Optional[str] = None,
    reason: str = "restock",
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Synchronous wrapper that runs the same logic as the Celery task (useful for tests or scripts).
    """
    return record_inventory_change.run(
        product_sku, restock_amount, actor=actor, reason=reason, metadata=metadata
    )


# Demo CLI
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Demo record_inventory_change task")
    parser.add_argument("--sku", default="DEMO-SKU-001")
    parser.add_argument("--amount", default="5")
    parser.add_argument("--actor", default="cli-demo")
    parser.add_argument("--reason", default="restock")
    parser.add_argument("--sync", action="store_true", help="Run synchronously instead of sending to Celery")
    args = parser.parse_args()

    if args.sync:
        result = record_inventory_change_sync(args.sku, args.amount, actor=args.actor, reason=args.reason, metadata={"demo": True})
        print("Sync result:", result)
    else:
        async_result = record_inventory_change.delay(args.sku, args.amount, actor=args.actor, reason=args.reason, metadata={"demo": True})
        print("Task enqueued, task_id=", async_result.id)