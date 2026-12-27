"""Supplier model for pharmacy suppliers."""

from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, 
    Text, Numeric
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin


class Supplier(Base, TimestampMixin):
    """Supplier model for managing pharmacy suppliers."""
    __tablename__ = "suppliers"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique supplier ID")
    name = Column(String(100), nullable=False, comment="Supplier company name")
    phone = Column(String(20), nullable=True, comment="Contact phone number")
    email = Column(String(100), nullable=True, comment="Contact email address")
    address = Column(Text, nullable=True, comment="Supplier address")
    notes = Column(Text, nullable=True, comment="Additional notes about supplier")
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    batches = relationship("MedicineBatch", back_populates="supplier")
    purchase_items = relationship("PurchaseItem", back_populates="supplier_ref")
    
    # Arabic display name
    ARABIC_LABEL = "اسم المورد"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    def __repr__(self):
        return f"<Supplier {self.name}>"
    
    @property
    def arabic_name(self) -> str:
        """Get Arabic display name."""
        return self.name