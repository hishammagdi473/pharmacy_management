"""CashSession model for tracking cashier session opening/closing."""

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime, 
    ForeignKey, Index, Text
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin


class CashSession(Base, TimestampMixin):
    """Cash session model for tracking cashier work sessions."""
    __tablename__ = "cash_sessions"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique cash session ID")
    user_id = Column(
        Integer, 
        ForeignKey("users.id")
    )
    opening_amount = Column(
        Numeric(14, 2), 
        nullable=False
    )
    closing_amount = Column(
        Numeric(14, 2), 
        nullable=True
    )
    total_sales = Column(
        Numeric(14, 2), 
        default=0, 
        nullable=False
    )
    total_refunds = Column(
        Numeric(14, 2), 
        default=0, 
        nullable=False
    )
    opening_date = Column(
        DateTime, 
        nullable=False
    )
    closing_date = Column(
        DateTime, 
        nullable=True
    )
    status = Column(
        String(20), 
        default="Open", 
        nullable=False
    )
    
    # Relationships
    user = relationship("User", back_populates="cash_sessions")
    payments = relationship(
        "Payment", 
        back_populates="cash_session",
        cascade="all, delete-orphan"
    )
    
    # Indexes
    __table_args__ = (
        Index("ix_cash_sessions_user", "user_id"),
        Index("ix_cash_sessions_status", "status"),
        Index("ix_cash_sessions_date", "opening_date"),
    )
    
    # Constants
    STATUS_CHOICES = ["Open", "Closed"]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.opening_date:
            self.opening_date = datetime.now(timezone.utc)
    
    @property
    def is_open(self) -> bool:
        """Check if cash session is still open."""
        return self.status == "Open"
    
    @property
    def net_profit(self) -> float:
        """Calculate net profit for the session."""
        from decimal import Decimal
        return float(self.total_sales) - float(self.total_refunds)
    
    def close_session(self, closing_cash: float, user_id: int):
        """
        Close the cash session.
        
        Args:
            closing_cash: Cash count at closing
            user_id: ID of the user closing the session
        """
        self.closing_amount = closing_cash
        self.closing_date = datetime.now(timezone.utc)
        self.status = "Closed"
        # Note: total_sales and total_refunds would be calculated
        # from associated sales and returns
    
    def __repr__(self):
        return f"<CashSession user-{self.user_id} {'Open' if self.is_open else 'Closed'}>"