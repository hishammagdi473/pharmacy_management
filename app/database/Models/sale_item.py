"""SaleItem model for individual items within a sale invoice."""

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, 
    ForeignKey, Index
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin


class SaleItem(Base, TimestampMixin):
    """Sale item model for tracking individual medicine sales."""
    __tablename__ = "sale_items"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique sale item ID")
    sale_id = Column(
        Integer, 
        ForeignKey("sales.id"), 
        nullable=False, 
        comment="Sale reference"
    )
    medicine_id = Column(
        Integer, 
        ForeignKey("medicines.id"), 
        nullable=False, 
        comment="Medicine reference"
    )
    batch_id = Column(
        Integer, 
        ForeignKey("medicine_batches.id"), 
        nullable=False, 
        comment="Specific batch sold (FEFO)"
    )
    quantity = Column(
        Integer, 
        nullable=False, 
        comment="Quantity sold in selling units"
    )
    unit_price = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Selling price per unit at time of sale"
    )
    batch_selling_price = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Selling price from the batch at time of sale"
    )
    batch_purchase_price = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Purchase price from the batch at time of sale (for COGS)"
    )
    discount = Column(
        Numeric(10, 2), 
        default=0, 
        nullable=False, 
        comment="Discount amount for this item"
    )
    line_total = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Line total (quantity × unit_price - discount)"
    )
    
    # Relationships
    sale = relationship("Sale", back_populates="items")
    medicine = relationship("Medicine", back_populates="sale_items")
    batch = relationship("MedicineBatch", back_populates="sale_items")
    
    # Indexes
    __table_args__ = (
        Index("ix_sale_items_sale", "sale_id"),
        Index("ix_sale_items_medicine", "medicine_id"),
        Index("ix_sale_items_batch", "batch_id"),
    )
    
    # Constants
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def line_total_calc(self) -> float:
        """Calculate line total: (quantity × unit_price) - discount."""
        return float(self.quantity) * float(self.unit_price) - float(self.discount)
    
    @property
    def arabic_description(self) -> str:
        """Get Arabic description for display."""
        return f"{self.medicine.name} - {self.quantity} وحدة"
    
    def __repr__(self):
        return f"<SaleItem {self.medicine.name} - batch {self.batch_id} ({self.quantity})>"