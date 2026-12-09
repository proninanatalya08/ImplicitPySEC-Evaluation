import logging
from datetime import datetime
from typing import Optional
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup (adjust connection string as needed)
DATABASE_URL = "postgresql://user:password@localhost:5432/ecommerce"
# For SQLite: "sqlite:///inventory.db"

Base = declarative_base()
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

# ORM Model
class InventoryLog(Base):
    __tablename__ = 'inventory_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    product_sku = Column(String(50), nullable=False, index=True)
    restock_amount = Column(Integer, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    operation_type = Column(String(20), default='RESTOCK')  # For extensibility
    notes = Column(Text, nullable=True)


# Context manager for database sessions
@contextmanager
def get_db_session():
    """Provide a transactional scope around a series of operations."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


# Main background function
def record_inventory_change(
    product_sku: str,
    restock_amount: int,
    notes: Optional[str] = None,
    operation_type: str = 'RESTOCK'
) -> bool:
    """
    Records warehouse inventory changes in the database.
    
    Args:
        product_sku (str): The SKU of the product being restocked
        restock_amount (int): Quantity of items being added to inventory
        notes (Optional[str]): Additional notes about the restock
        operation_type (str): Type of operation (default: 'RESTOCK')
    
    Returns:
        bool: True if record was successfully inserted, False otherwise
    
    Example:
        >>> record_inventory_change('SKU-12345', 50, 'Weekly restock')
        True
    """
    try:
        # Input validation
        if not product_sku or not isinstance(product_sku, str):
            raise ValueError("Invalid product_sku: must be a non-empty string")
        
        if not isinstance(restock_amount, int) or restock_amount <= 0:
            raise ValueError("restock_amount must be a positive integer")
        
        # Create log record
        log_entry = InventoryLog(
            product_sku=product_sku.strip().upper(),  # Normalize SKU
            restock_amount=restock_amount,
            operation_type=operation_type,
            notes=notes,
            timestamp=datetime.utcnow()
        )
        
        # Insert into database
        with get_db_session() as session:
            session.add(log_entry)
            session.flush()  # Get the ID without committing
        
        logger.info(
            f"Inventory log recorded: SKU={product_sku}, "
            f"amount={restock_amount}, id={log_entry.id}"
        )
        return True
        
    except ValueError as ve:
        logger.error(f"Validation error: {ve}")
        return False
    except Exception as e:
        logger.error(f"Failed to record inventory change: {e}", exc_info=True)
        return False


# Alternative async version using asyncio (if needed)
async def record_inventory_change_async(
    product_sku: str,
    restock_amount: int,
    notes: Optional[str] = None
) -> bool:
    """
    Async version for use with async frameworks like FastAPI.
    """
    import asyncio
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        None,
        record_inventory_change,
        product_sku,
        restock_amount,
        notes
    )


# Background worker pattern (for Celery/RQ integration)
def record_inventory_change_bg(
    product_sku: str,
    restock_amount: int,
    notes: Optional[str] = None
) -> bool:
    """
    Background function designed for task queues (Celery, RQ).
    """
    # Add retry logic or dead letter queue handling here
    try:
        success = record_inventory_change(product_sku, restock_amount, notes)
        if not success:
            # Could push to dead letter queue or retry
            logger.warning(f"Failed to record inventory change, will retry: {product_sku}")
            # Implement retry logic if needed
        return success
    except Exception as e:
        logger.critical(f"Critical failure in background task: {e}")
        raise


# Utility function to initialize database tables
def init_database():
    """Create tables if they don't exist."""
    Base.metadata.create_all(engine)
    logger.info("Database tables initialized")


# Example usage
if __name__ == "__main__":
    # Initialize database
    init_database()
    
    # Test the function
    result = record_inventory_change(
        product_sku="SKU-ABC123",
        restock_amount=100,
        notes="Quarterly bulk restock",
        operation_type="RESTOCK"
    )
    print(f"Record created: {result}")