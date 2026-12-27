"""PurchaseItem model for tracking individual items within a purchase order."""

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, Date, 
    ForeignKey, Index
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin


class PurchaseItem(Base, TimestampMixin):
    """Purchase item model linking purchases to medicines and batches."""
    __tablename__ = "purchase_items"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique purchase item ID")
    purchase_id = Column(
        Integer, 
        ForeignKey("purchases.id"), 
        nullable=False, 
        comment="Purchase reference"
    )
    medicine_id = Column(
        Integer, 
        ForeignKey("medicines.id"), 
        nullable=False, 
        comment="Medicine reference"
    )
    batch_number = Column(
        String(50), 
        nullable=False, 
        comment="Batch number received"
    )
    quantity = Column(
        Integer, 
        nullable=False, 
        comment="Quantity in base units received"
    )
    purchase_price = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Purchase price per base unit"
    )
    selling_price = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Planned selling price per base unit"
    )
    expiry_date = Column(
        Date, 
        nullable=False, 
        comment="Batch expiry date"
    )
    line_total = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Line total (quantity × purchase_price)"
    )
    
    # Relationships
    purchase = relationship("Purchase", back_populates="items")
    medicine = relationship("Medicine", back_populates="purchase_items")
    batch_ref = relationship(
        "MedicineBatch", 
        foreign_keys=[batch_number],  # Simplified - in reality would use batch_id
        viewonly=True
    )
    
    # Indexes
    __table_args__ = (
        Index("ix_purchase_items_purchase", "purchase_id"),
        Index("ix_purchase_items_medicine", "medicine_id"),
    )
    
    # Constants
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def line_total_calc(self) -> float:
        """Calculate line total."""
        return float(self.quantity) * float(self.purchase_price)
    
    def __repr__(self):
        return f"<PurchaseItem {self.batch_number} - {self.medicine.name} ({self.quantity})>"