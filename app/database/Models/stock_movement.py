"""StockMovement model for tracking all inventory changes."""

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, 
    ForeignKey, Index, Text
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin
from app.core.constants import MovementType


class StockMovement(Base, TimestampMixin):
    """Stock movement model for tracking all inventory changes."""
    __tablename__ = "stock_movements"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique stock movement ID")
    medicine_id = Column(
        Integer, 
        ForeignKey("medicines.id"), 
        nullable=False, 
        comment="Medicine affected"
    )
    batch_id = Column(
        Integer, 
        ForeignKey("medicine_batches.id"), 
        nullable=True, 
        comment="Specific batch affected (nullable for medicine-level)"
    )
    movement_type = Column(
        String(20), 
        nullable=False, 
        comment="Type of movement (Purchase, Sale, Return, Adjustment)"
    )
    quantity = Column(
        Integer, 
        nullable=False, 
        comment="Quantity changed (positive value, direction by type)"
    )
    reference_id = Column(
        Integer, 
        nullable=True, 
        comment="ID of referenced transaction (purchase/sale/return id)"
    )
    reference_type = Column(
        String(20), 
        nullable=True, 
        comment="Type of reference (purchase, sale, return, adjustment)"
    )
    notes = Column(
        Text, 
        nullable=True, 
        comment="Additional notes about the movement"
    )
    
    # Relationships
    medicine = relationship("Medicine", back_populates="stock_movements")
    batch = relationship("MedicineBatch", back_populates="stock_movements")
    
    # Indexes for performance
    __table_args__ = (
        Index("ix_stock_movements_medicine", "medicine_id"),
        Index("ix_stock_movements_date", "created_at"),
        Index("ix_stock_movements_type", "movement_type"),
        Index("ix_stock_movements_reference", "reference_id", "reference_type"),
        Index("ix_stock_movements_medicine_date", "medicine_id", "created_at"),
    )
    
    # Constants
    MOVEMENT_TYPES = [
        (MovementType.PURCHASE, "Purchase"),
        (MovementType.SALE, "Sale"),
        (MovementType.RETURN, "Return"),
        (MovementType.ADJUSTMENT, "Adjustment"),
    ]
    
    # Validation
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def movement_type_arabic(self) -> str:
        """Get Arabic description of movement type."""
        type_map = {
            MovementType.PURCHASE: "صرف شراء",
            MovementType.SALE: "صرف بيع",
            MovementType.RETURN: "مرتجع",
            MovementType.ADJUSTMENT: " تعديل",
        }
        return type_map.get(self.movement_type, self.movement_type)
    
    @property
    def is_increasing(self) -> bool:
        """Check if this movement increases stock."""
        return self.movement_type in [MovementType.PURCHASE, MovementType.RETURN, MovementType.ADJUSTMENT]
    
    @property
    def is_decreasing(self) -> bool:
        """Check if this movement decreases stock."""
        return self.movement_type == MovementType.SALE
    
    def __repr__(self):
        return f"<StockMovement {self.movement_type} - {self.medicine.name} ({self.quantity})>"