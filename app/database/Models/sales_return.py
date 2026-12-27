"""Sales Return model for tracking medicine returns and refunds."""

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, 
    ForeignKey, Index, Boolean, Text
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin


class SalesReturn(Base, TimestampMixin):
    """Sales return model for tracking medicine returns."""
    __tablename__ = "sales_returns"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique return ID")
    original_sale_id = Column(
        Integer, 
        ForeignKey("sales.id"), 
        nullable=False, 
        comment="Original sale invoice ID"
    )
    return_date = Column(
        DateTime, 
        nullable=False, 
        comment="Date the return was processed"
    )
    cashier_id = Column(
        Integer, 
        ForeignKey("users.id"), 
        nullable=False, 
        comment="Cashier processing the return"
    )
    total_refund = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Total refund amount in EGP"
    )
    status = Column(
        String(20), 
        default="Completed", 
        nullable=False, 
        comment="Return status (Completed, Partial)"
    )
    reason = Column(
        String(100), 
        nullable=True, 
        comment="Reason for return"
    )
    
    # Relationships
    original_sale = relationship("Sale", back_populates="returns")
    cashier = relationship("User", back_populates="processed_returns")
    items = relationship(
        "ReturnItem", 
        back_populates="return_obj",
        cascade="all, delete-orphan"
    )
    
    # Indexes
    __table_args__ = (
        Index("ix_returns_original_sale", "original_sale_id"),
        Index("ix_returns_date", "return_date"),
        Index("ix_returns_cashier", "cashier_id"),
    )
    
    # Constants
    RETURN_STATUS_CHOICES = ["Completed", "Partial"]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def refund_breakdown(self) -> dict:
        """Get refund breakdown by item."""
        from app.database.models.return_item import ReturnItem
        
        items_data = []
        total = 0.0
        
        for item in self.items:
            item_data = {
                "item": item,
                "refund_amount": float(item.refund_amount) if item else 0,
            }
            items_data.append(item_data)
            total += float(item.refund_amount) if item else 0
        
        return {
            "items": items_data,
            "total_refund": total,
            "item_count": len(self.items),
        }
    
    def can_full_return(self) -> bool:
        """Check if full original sale can be returned."""
        from app.database.models.sale_item import SaleItem
        
        # Check if all items have been fully returned
        original_items = self.original_sale.items
        returned_items = self.items
        
        if len(returned_items) >= len(original_items):
            # Check quantities
            for orig_item in original_items:
                returned_item = next(
                    (ri for ri in returned_items if ri.medicine_id == orig_item.medicine_id),
                    None
                )
                if not returned_item or float(returned_item.returned_quantity) < float(orig_item.quantity):
                    return False
            return True
        return False
    
    def __repr__(self):
        return f"<Return #{self.id} - Sale {self.original_sale_id} ({self.return_date})>"