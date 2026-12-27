"""Purchase model for tracking supplier purchases and inventory restocking."""

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, 
    ForeignKey, Index, Boolean
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin


class Purchase(Base, TimestampMixin):
    """Purchase order model for tracking supplier purchases."""
    __tablename__ = "purchases"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique purchase ID")
    supplier_id = Column(
        Integer, 
        ForeignKey("suppliers.id"), 
        nullable=False, 
        comment="Supplier reference"
    )
    purchase_number = Column(
        String(20), 
        unique=True, 
        nullable=False, 
        comment="Purchase order number"
    )
    invoice_reference = Column(
        String(50), 
        nullable=True, 
        comment="Invoice reference number"
    )
    total_amount = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Total purchase amount in EGP"
    )
    paid_amount = Column(
        Numeric(14, 2), 
        default=0, 
        nullable=False, 
        comment="Amount already paid"
    )
    remaining_amount = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Remaining balance to pay"
    )
    created_by = Column(
        Integer, 
        ForeignKey("users.id"), 
        nullable=False, 
        comment="User who created the purchase"
    )
    status = Column(
        String(20), 
        default="Completed", 
        nullable=False, 
        comment="Purchase status (Completed, Partial, Cancelled)"
    )
    
    # Relationships
    creator = relationship("User", back_populates="created_purchases")
    items = relationship(
        "PurchaseItem", 
        back_populates="purchase",
        cascade="all, delete-orphan"
    )
    
    # Indexes
    __table_args__ = (
        Index("ix_purchases_supplier", "supplier_id"),
        Index("ix_purchases_number", "purchase_number"),
        Index("ix_purchases_date", "created_at"),
    )
    
    # Constants
    PURCHASE_STATUS_CHOICES = ["Completed", "Partial", "Cancelled"]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def balance(self) -> float:
        """Get remaining balance."""
        return float(self.remaining_amount)
    
    def update_payment(self, amount: float, user_id: int):
        """
        Update payment amounts.
        
        Args:
            amount: Payment amount
            user_id: ID of the user making the payment
        """
        from app.database.models.stock_movements import StockMovement
        
        self.paid_amount += amount
        self.remaining_amount = float(self.total_amount) - self.paid_amount
        self.updated_at = datetime.now(timezone.utc)
        
        # Create stock movement for payment
        # Note: Payment alone doesn't create stock movement
        # Stock is created when purchase items are processed
    
    def is_fully_paid(self) -> bool:
        """Check if purchase is fully paid."""
        return self.paid_amount >= self.total_amount
    
    def __repr__(self):
        return f"<Purchase {self.purchase_number} - {self.supplier.name}>"