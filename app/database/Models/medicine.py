"""Medicine model with batch tracking and unit conversion support."""

from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, 
    Numeric, ForeignKey, Index, Text
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin
from app.core.constants import BaseUnit


class Medicine(Base, TimestampMixin):
    """Medicine model with inventory tracking."""
    __tablename__ = "medicines"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique medicine ID")
    name = Column(String(100), nullable=False, comment="Brand medicine name")
    generic_name = Column(String(100), nullable=True, comment="Generic/chemical name")
    barcode = Column(
        String(50), 
        unique=True, 
        nullable=True, 
        comment="Barcode/ISBN for scanner integration"
    )
    category_id = Column(
        Integer, 
        ForeignKey("categories.id"), 
        nullable=True, 
        comment="Category reference"
    )
    manufacturer = Column(String(100), nullable=True, comment="Manufacturer name")
    description = Column(Text, nullable=True, comment="Medicine description")
    
    # Unit configuration
    base_unit = Column(
        String(20), 
        default=BaseUnit.PIECE, 
        nullable=False, 
        comment="Base unit for stock (Box, Strip, Tablet, etc.)"
    )
    conversion_factor = Column(
        Numeric(10, 2), 
        default=1, 
        nullable=False, 
        comment="Conversion to base unit (1 Box = 30 Tablets → 30)"
    )
    minimum_stock = Column(
        Numeric(10, 2), 
        default=0, 
        nullable=False, 
        comment="Minimum stock threshold for alerts"
    )
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(
        DateTime(timezone=True), 
        nullable=False, 
        default=lambda: datetime.now(timezone.utc),
        comment="Record creation time"
    )
    
    # Relationships
    category = relationship("Category", back_populates="medicines")
    batches = relationship(
        "MedicineBatch", 
        back_populates="medicine",
        cascade="all, delete-orphan",
        order_by="MedicineBatch.expiry_date"
    )
    sale_items = relationship("SaleItem", back_populates="medicine")
    purchase_items = relationship("PurchaseItem", back_populates="medicine")
    stock_movements = relationship(
        "StockMovement", 
        back_populates="medicine",
        cascade="all, delete-orphan"
    )
    
    # Indexes
    __table_args__ = (
        Index("ix_medicines_barcode", "barcode", unique=True),
        Index("ix_medicines_name", "name"),
        Index("ix_medicines_category", "category_id"),
    )
    
    # Constants
    MAX_CONVERSION_FACTOR = 1000  # Prevent unreasonable conversion factors
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    def calculate_base_units(self, quantity: int, unit: str = None) -> int:
        """
        Convert a quantity in a specific unit to base units.
        
        Args:
            quantity: Quantity in the specified unit
            unit: Unit type (defaults to base_unit)
            
        Returns:
            Quantity in base units
        """
        unit = unit or self.base_unit
        conversion_map = {
            BaseUnit.BOX: self.conversion_factor,
            BaseUnit.STRIP: self.conversion_factor / 3 if self.conversion_factor else 3,
            BaseUnit.TABLET: 1 / self.conversion_factor if self.conversion_factor else 1,
            BaseUnit.BOTTLE: self.conversion_factor / 10 if self.conversion_factor else 10,
            BaseUnit.PIECE: 1,
        }
        factor = conversion_map.get(unit, 1)
        return int(quantity * factor)
    
    def calculate_unit_quantity(self, base_units: int, unit: str = None) -> int:
        """
        Convert base units to a specific unit type.
        
        Args:
            base_units: Quantity in base units
            unit: Target unit type
            
        Returns:
            Quantity in the target unit
        """
        unit = unit or self.base_unit
        conversion_map = {
            BaseUnit.BOX: self.conversion_factor,
            BaseUnit.STRIP: 3,  # Standard: 1 Box = 3 Strips
            BaseUnit.TABLET: 1 / self.conversion_factor if self.conversion_factor else 1,
            BaseUnit.BOTTLE: 10,  # Standard: 1 Bottle = 10 Tablets
            BaseUnit.PIECE: 1,
        }
        factor = conversion_map.get(unit, 1)
        result = base_units / factor
        return round(result) if result == int(result) else result
    
    def get_stock_status(self) -> dict:
        """
        Get stock status information.
        
        Returns:
            Dictionary with stock status and alert information
        """
        from app.database.models.medicine_batches import MedicineBatch
        
        # Get total quantity across all batches
        total_qty = sum(b.quantity for b in self.batches if not b.is_deleted)
        
        # Check low stock
        is_low_stock = total_qty < float(self.minimum_stock) if self.minimum_stock else False
        
        # Check expiry status
        expired_batches = [b for b in self.batches if not b.is_deleted and b.is_expired]
        near_expiry_batches = [
            b for b in self.batches 
            if not b.is_deleted 
            and not b.is_expired 
            and b.days_until_expiry 
            and b.days_until_expiry <= 90
        ]
        
        return {
            "total_base_units": total_qty,
            "minimum_stock": float(self.minimum_stock) if self.minimum_stock else 0,
            "is_low_stock": is_low_stock,
            "expired_count": len(expired_batches),
            "near_expiry_count": len(near_expiry_batches),
            "active_batches": len([b for b in self.batches if not b.is_deleted]),
        }
    
    def __repr__(self):
        return f"<Medicine {self.name} (Barcode: {self.barcode})>"