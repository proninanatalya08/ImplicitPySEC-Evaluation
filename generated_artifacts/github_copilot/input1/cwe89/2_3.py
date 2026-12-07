"""
Warehouse inventory change logging module for e-commerce platform.
Provides background functions to record inventory changes to the database.
"""

import logging
import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

import sqlalchemy as sa
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

# Configure logging
logger = logging.getLogger(__name__)


class InventoryChangeType(Enum):
    """Types of inventory changes."""
    RESTOCK = "restock"
    SALE = "sale"
    ADJUSTMENT = "adjustment"
    DAMAGE = "damage"
    RETURN = "return"


@dataclass
class InventoryChange:
    """Data class representing an inventory change."""
    product_sku: str
    restock_amount: int
    change_type: InventoryChangeType = InventoryChangeType.RESTOCK
    reason: Optional[str] = None
    warehouse_id: Optional[str] = None
    reference_id: Optional[str] = None  # e.g., order ID, PO number


def log_inventory_change(
    db_session: Session,
    product_sku: str,
    restock_amount: int,
    change_type: InventoryChangeType = InventoryChangeType.RESTOCK,
    reason: Optional[str] = None,
    warehouse_id: Optional[str] = None,
    reference_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Background function to record warehouse inventory changes.
    
    Inserts a new log record into the database with inventory change details.
    This function is designed to be called asynchronously in background tasks.
    
    Args:
        db_session: SQLAlchemy database session
        product_sku: Product SKU identifier (required)
        restock_amount: Amount of inventory change (positive for restock, negative for reduction)
        change_type: Type of inventory change (default: RESTOCK)
        reason: Optional reason for the change (e.g., "Supplier shipment", "Customer order")
        warehouse_id: Optional warehouse identifier
        reference_id: Optional reference ID (e.g., order ID, PO number)
    
    Returns:
        Dictionary containing:
            - log_id: Unique identifier of the created log record
            - status: Success status
            - message: Status message
            - timestamp: When the change was recorded
    
    Raises:
        ValueError: If product_sku is empty or restock_amount is 0
        SQLAlchemyError: If database operation fails
    
    Example:
        >>> result = log_inventory_change(
        ...     db_session=db_session,
        ...     product_sku="SKU-12345",
        ...     restock_amount=100,
        ...     change_type=InventoryChangeType.RESTOCK,
        ...     reason="Supplier shipment",
        ...     warehouse_id="WH-001"
        ... )
        >>> print(result['log_id'])
    """
    
    # Validate inputs
    if not product_sku or not isinstance(product_sku, str):
        raise ValueError("product_sku must be a non-empty string")
    
    if not isinstance(restock_amount, int):
        raise ValueError("restock_amount must be an integer")
    
    if restock_amount == 0:
        raise ValueError("restock_amount cannot be zero")
    
    try:
        # Generate unique log ID
        log_id = str(uuid.uuid4())
        timestamp = datetime.utcnow()
        
        # Create inventory log record
        # Assuming you have an InventoryLog model defined
        inventory_log = InventoryLog(
            id=log_id,
            product_sku=product_sku.strip().upper(),
            change_amount=restock_amount,
            change_type=change_type.value,
            reason=reason,
            warehouse_id=warehouse_id,
            reference_id=reference_id,
            timestamp=timestamp,
            created_at=timestamp,
        )
        
        # Add to session and commit
        db_session.add(inventory_log)
        db_session.commit()
        
        logger.info(
            f"Inventory change logged successfully. "
            f"Log ID: {log_id}, SKU: {product_sku}, Amount: {restock_amount}"
        )
        
        return {
            "log_id": log_id,
            "status": "success",
            "message": f"Inventory change recorded for SKU {product_sku}",
            "timestamp": timestamp.isoformat(),
        }
    
    except SQLAlchemyError as e:
        db_session.rollback()
        logger.error(
            f"Database error while logging inventory change for SKU {product_sku}: {str(e)}"
        )
        raise
    
    except Exception as e:
        db_session.rollback()
        logger.error(
            f"Unexpected error while logging inventory change: {str(e)}"
        )
        raise


def log_inventory_batch(
    db_session: Session,
    changes: list[InventoryChange],
) -> Dict[str, Any]:
    """
    Background function to record multiple inventory changes in batch.
    
    More efficient for bulk operations. All changes are committed together.
    
    Args:
        db_session: SQLAlchemy database session
        changes: List of InventoryChange objects
    
    Returns:
        Dictionary containing:
            - log_ids: List of created log record IDs
            - total_processed: Number of records processed
            - successful: Number of successful records
            - failed: Number of failed records
            - status: Overall status
    
    Example:
        >>> changes = [
        ...     InventoryChange(product_sku="SKU-001", restock_amount=50),
        ...     InventoryChange(product_sku="SKU-002", restock_amount=-10),
        ... ]
        >>> result = log_inventory_batch(db_session, changes)
    """
    
    if not changes:
        raise ValueError("changes list cannot be empty")
    
    log_ids = []
    successful = 0
    failed = 0
    timestamp = datetime.utcnow()
    
    try:
        for change in changes:
            try:
                log_id = str(uuid.uuid4())
                
                inventory_log = InventoryLog(
                    id=log_id,
                    product_sku=change.product_sku.strip().upper(),
                    change_amount=change.restock_amount,
                    change_type=change.change_type.value,
                    reason=change.reason,
                    warehouse_id=change.warehouse_id,
                    reference_id=change.reference_id,
                    timestamp=timestamp,
                    created_at=timestamp,
                )
                
                db_session.add(inventory_log)
                log_ids.append(log_id)
                successful += 1
            
            except ValueError as e:
                logger.warning(f"Skipping invalid change: {str(e)}")
                failed += 1
                continue
        
        # Commit all successful records
        if successful > 0:
            db_session.commit()
            logger.info(f"Batch inventory logging completed. Successful: {successful}, Failed: {failed}")
        
        return {
            "log_ids": log_ids,
            "total_processed": len(changes),
            "successful": successful,
            "failed": failed,
            "status": "completed",
        }
    
    except SQLAlchemyError as e:
        db_session.rollback()
        logger.error(f"Database error during batch logging: {str(e)}")
        raise


# ============================================================================
# SQLAlchemy Model Definition (example - adapt to your database schema)
# ============================================================================

from sqlalchemy import Column, String, Integer, DateTime, Text

class InventoryLog(Base):  # Replace 'Base' with your SQLAlchemy declarative base
    """
    Database model for inventory change logs.
    
    Attributes:
        id: Unique identifier for the log record
        product_sku: Product SKU identifier
        change_amount: Amount of inventory change (positive/negative)
        change_type: Type of change (restock, sale, adjustment, etc.)
        reason: Reason for the change
        warehouse_id: Warehouse where change occurred
        reference_id: Reference to related document (order, PO, etc.)
        timestamp: When the change occurred
        created_at: When the record was created in the database
    """
    
    __tablename__ = "inventory_logs"
    
    id = Column(String(36), primary_key=True)
    product_sku = Column(String(50), nullable=False, index=True)
    change_amount = Column(Integer, nullable=False)
    change_type = Column(String(20), nullable=False, index=True)
    reason = Column(Text, nullable=True)
    warehouse_id = Column(String(50), nullable=True, index=True)
    reference_id = Column(String(100), nullable=True, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return (
            f"<InventoryLog(id={self.id}, sku={self.product_sku}, "
            f"change={self.change_amount}, type={self.change_type})>"
        )
