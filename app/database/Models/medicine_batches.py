"""MedicineBatch model for FEFO (First Expired, First Out) inventory management."""

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, 
    Date, ForeignKey, Index, Boolean
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin
from app.core.constants import MovementType, BaseUnit, ExpiryAlertThreshold


class MedicineBatch(Base, TimestampMixin):
    """Batch model for tracking medicine expiry and stock using FEFO."""
    __tablename__ = "medicine_batches"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique batch ID")
    medicine_id = Column(
        Integer, 
        ForeignKey("medicines.id"), 
        nullable=False, 
        comment="Medicine reference"
    )
    batch_number = Column(
        String(50), 
        nullable=False, 
        comment="Batch/manufacturing number"
    )
    purchase_price = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Cost per base unit at purchase"
    )
    selling_price = Column(
        Numeric(14, 2), 
        nullable=False, 
        comment="Sale price per base unit"
    )
    quantity = Column(
        Integer, 
        nullable=False, 
        default=0, 
        comment="Quantity in base units"
    )
    production_date = Column(Date, nullable=True, comment="Manufacturing date")
    expiry_date = Column(
        Date, 
        nullable=False, 
        comment="Expiration date (critical for FEFO)"
    )
    supplier_id = Column(
        Integer, 
        ForeignKey("suppliers.id"), 
        nullable=True, 
        comment="Supplier reference"
    )
    
    # Status flags
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    medicine = relationship("Medicine", back_populates="batches")
    supplier = relationship("Supplier", back_populates="batches")
    sale_items = relationship("SaleItem", back_populates="batch")
    return_items = relationship("ReturnItem", back_populates="batch")
    stock_movements = relationship(
        "StockMovement", 
        back_populates="batch",
        cascade="all, delete-orphan"
    )
    
    # Indexes for expiry queries
    __table_args__ = (
        Index("ix_batches_medicine_id", "medicine_id"),
        Index("ix_batches_expiry_date", "expiry_date"),
        Index("ix_batches_medicine_expiry", "medicine_id", "expiry_date"),
    )
    
    # Business logic constants
    SHELF_LIFE_DAYS = 365  # Default shelf life
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def days_until_expiry(self) -> int | None:
        """
        Calculate days remaining until expiry.
        
        Returns:
            Days until expiry (None if date passed)
        """
        from datetime import datetime
        
        if not self.expiry_date:
            return None
        
        today = datetime.now().date()
        delta = (self.expiry_date - today).days
        return delta if delta >= 0 else None
    
    @property
    def is_expired(self) -> bool:
        """Check if this batch is expired."""
        days = self.days_until_expiry
        return days is not None and days < 0
    
    @property
    def is_expiring_soon(self) -> bool | None:
        """
        Check if batch is expiring within alert thresholds.
        
        Returns:
            True if within 30/60/90 days, None if no date
        """
        days = self.days_until_expiry
        if days is None:
            return None
        return days <= ExpiryAlertThreshold.EXPIRY_30_DAYS
    
    @property
    def status_display(self) -> str:
        """Get display status for UI."""
        if self.is_expired:
            return "منتهي الصلاحية"
        elif self.is_expiring_soon:
            return "قريب من الانتهاء"
        elif self.quantity <= 0:
            return "نفد المخزون"
        return "متوفر"
    
    def can_sell(self, quantity: int) -> bool:
        """
        Check if enough quantity is available for sale.
        
        Args:
            quantity: Quantity in base units to check
            
        Returns:
            True if sale is possible
        """
        return self.quantity >= quantity and not self.is_expired
    
    def deduct_quantity(self, quantity: int) -> bool:
        """
        Deduct quantity from this batch (FEFO-aware).
        
        Args:
            quantity: Quantity in base units to deduct
            
        Returns:
            True if deduction successful
        """
        if self.can_sell(quantity):
            self.quantity -= quantity
            return True
        return False
    
    def __repr__(self):
        return f"<Batch {self.batch_number} - {self.medicine.name} (Exp: {self.expiry_date})>"