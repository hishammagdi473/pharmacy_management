"""ReturnItem model for tracking individual items within a sales return."""

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, 
    ForeignKey, Index
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin


class ReturnItem(Base, TimestampMixin):
    """Return item model for tracking returned medicine quantities."""
    __tablename__ = "return_items"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique return item ID")
    return_obj_id = Column(
        Integer, 
        ForeignKey("sales_returns.id"), 
        nullable=False, 
        comment="Return reference"
    )
    medicine_id = Column(
        Integer, 
        ForeignKey("medicines.id"), 
        nullable=False, 
        comment="Medicine being returned"
    )
    batch_id = Column(
        Integer, 
        ForeignKey("medicine_batches.id"), 
        nullable=True, 
        comment="Batch being returned"
    )
    original_quantity = Column(
        Integer, 
        nullable=False, 
        comment="Quantity originally sold"
    )
    returned_quantity = Column(
        Integer, 
        nullable=False, 
        comment="Quantity being returned (must not exceed original)"
    )
    refund_amount = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Refund amount for this item"
    )
    
    # Relationships
    return_obj = relationship("SalesReturn", back_populates="items")
    medicine = relationship("Medicine", back_populates="return_items")
    batch = relationship("MedicineBatch", back_populates="return_items")
    
    # Indexes
    __table_args__ = (
        Index("ix_return_items_return", "return_obj_id"),
        Index("ix_return_items_medicine", "medicine_id"),
    )
    
    # Constants and validation
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def is_within_limit(self) -> bool:
        """Check if returned quantity does not exceed original."""
        return self.returned_quantity <= self.original_quantity
    
    @property
    def refund_percentage(self) -> float:
        """Calculate refund percentage of original price."""
        if self.original_quantity > 0:
            return (float(self.refund_amount) / (float(self.original_quantity) * 1.0)) * 100
        return 0.0
    
    def __repr__(self):
        return f"<ReturnItem {self.medicine.name} - Returned: {self.returned_quantity}/{self.original_quantity}>"