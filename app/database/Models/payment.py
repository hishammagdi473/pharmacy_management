"""Payment model for tracking payment methods."""

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, 
    ForeignKey, Index, Text
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin
from app.core.constants import PaymentMethod


class Payment(Base, TimestampMixin):
    """Payment model for tracking payment methods."""
    __tablename__ = "payments"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique payment ID")
    cash_session_id = Column(
        Integer, 
        ForeignKey("cash_sessions.id"), 
        nullable=True
    )
    sale_id = Column(
        Integer, 
        ForeignKey("sales.id"), 
        nullable=True
    )
    amount = Column(
        Numeric(14, 2), 
        nullable=False
    )
    payment_method = Column(
        String(20), 
        nullable=False
    )
    transaction_id = Column(
        String(50), 
        nullable=True
    )
    notes = Column(
        Text, 
        nullable=True
    )
    
    # Relationships
    cash_session = relationship("CashSession", back_populates="payments")
    sale = relationship("Sale", back_populates="payments")
    
    # Indexes
    __table_args__ = (
        Index("ix_payments_session", "cash_session_id"),
        Index("ix_payments_sale", "sale_id"),
        Index("ix_payments_date", "created_at"),
        Index("ix_payments_method", "payment_method"),
    )
    
    # Constants - Payment methods
    PAYMENT_METHODS = [PaymentMethod.CASH, PaymentMethod.CARD, PaymentMethod.TRANSFER, PaymentMethod.CHECK]
    PAYMENT_METHOD_CHOICES = [
        (PaymentMethod.CASH, "Cash"),
        (PaymentMethod.CARD, "Card"),
        (PaymentMethod.TRANSFER, "Transfer"),
        (PaymentMethod.CHECK, "Check"),
    ]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def method_arabic(self) -> str:
        """Get Arabic payment method name."""
        method_map = {
            PaymentMethod.CASH: "نقداً",
            PaymentMethod.CARD: "بطاقة",
            PaymentMethod.TRANSFER: "تحويل",
            PaymentMethod.CHECK: "شيك",
        }
        return method_map.get(self.payment_method, self.payment_method)
    
    def __repr__(self):
        return f"<Payment {self.payment_method} - {self.amount} EGP>"