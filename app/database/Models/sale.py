"""Sale model for tracking customer sales and invoices."""

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, 
    ForeignKey, Index, Boolean, Text
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin


class Sale(Base, TimestampMixin):
    """Sale model for tracking customer sales and invoices."""
    __tablename__ = "sales"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique sale ID")
    cashier_id = Column(
        Integer, 
        ForeignKey("users.id"), 
        nullable=True, 
        comment="Cashier who processed the sale (nullable for walk-in)"
    )
    discount = Column(
        Numeric(10, 2), 
        default=0, 
        nullable=False, 
        comment="Discount amount in EGP"
    )
    discount_percent = Column(
        Numeric(5, 2), 
        default=0, 
        nullable=False, 
        comment="Discount percentage"
    )
    total_amount = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Total before discount in EGP"
    )
    amount_after_discount = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Total after discount"
    )
    paid_amount = Column(
        Numeric(14, 2), 
        default=0, 
        nullable=False, 
        comment="Amount paid by customer"
    )
    remaining_amount = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Change due to customer"
    )
    status = Column(
        String(20), 
        default="Completed", 
        nullable=False, 
        comment="Sale status (Completed, Cancelled, Refunded)"
    )
    notes = Column(Text, nullable=True, comment="Additional notes")
    
    # Relationships
    cashier = relationship("User", back_populates="processed_sales")
    items = relationship(
        "SaleItem", 
        back_populates="sale",
        cascade="all, delete-orphan"
    )
    
    # Indexes
    __table_args__ = (
        Index("ix_sales_cashier", "cashier_id"),
        Index("ix_sales_date", "created_at"),
        Index("ix_sales_status", "status"),
    )
    
    # Constants
    SALE_STATUS_CHOICES = ["Completed", "Cancelled", "Refunded"]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def net_sales(self) -> float:
        """Get net sales (total after discount)."""
        return float(self.amount_after_discount)
    
    @property
    def gross_profit(self) -> float:
        """Get gross profit from this sale."""
        from app.database.models.medicine_batches import MedicineBatch
        from app.database.models.sale_item import SaleItem
        
        # Calculate COGS from sold items
        cogs = 0.0
        for item in self.items:
            # Get the batch that was sold from
            if item.batch_id:
                batch = MedicineBatch.query.get(item.batch_id) if hasattr(MedicineBatch, 'query') else None
                if batch:
                    cogs += float(item.line_total)  # Uses batch cost
        return cogs
    
    def get_change(self) -> float:
        """Get change due to customer."""
        return float(self.paid_amount) - float(self.amount_after_discount)
    
    def is_full_refund_possible(self) -> bool:
        """Check if full refund is possible."""
        return self.status == "Completed" and not self.is_void()
    
    def is_void(self) -> bool:
        """Check if sale is void/cancelled."""
        return self.status in ["Cancelled", "Refunded"]
    
    def __repr__(self):
        return f"<Sale #{self.id} - Cashier: {self.cashier_id} ({self.created_at})>"