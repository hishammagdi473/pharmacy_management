"""Settings model for pharmacy configuration."""

from sqlalchemy import (
    Column, Integer, String, Text, DateTime, 
    Boolean, Numeric, Index
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin


class Setting(Base, TimestampMixin):
    """Settings model for pharmacy configuration."""
    __tablename__ = "settings"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique setting ID")
    key = Column(
        String(50), 
        unique=True, 
        nullable=False
    )
    value = Column(
        Text, 
        nullable=True
    )
    description = Column(
        String(200), 
        nullable=True
    )
    is_configurable = Column(
        Boolean, 
        default=True, 
        nullable=False
    )
    
    # Indexes
    __table_args__ = (
        Index("ix_settings_key", "key"),
    )
    
    # Constants
    KEY_PHARMACY_NAME = "pharmacy_name"
    KEY_PHARMACY_ADDRESS = "pharmacy_address"
    KEY_PHARMACY_PHONE = "pharmacy_phone"
    KEY_PHARMACY_LOGO = "pharmacy_logo"
    KEY_INVOICE_FOOTER = "invoice_footer"
    KEY_LOW_STOCK_THRESHOLD = "low_stock_threshold"
    KEY_EXPIRY_ALERT_30 = "expiry_alert_30_days"
    KEY_EXPIRY_ALERT_60 = "expiry_alert_60_days"
    KEY_EXPIRY_ALERT_90 = "expiry_alert_90_days"
    
    # Default values
    DEFAULTS = {
        KEY_PHARMACY_NAME: "صيدلية النجاح",
        KEY_PHARMACY_ADDRESS: "القاهرة، مصر",
        KEY_PHARMACY_PHONE: "+20 2 1234 5678",
        KEY_INVOICE_FOOTER: "شكراً لثقتكم بنا",
        KEY_LOW_STOCK_THRESHOLD: "5",
        KEY_EXPIRY_ALERT_30: "30",
        KEY_EXPIRY_ALERT_60: "60",
        KEY_EXPIRY_ALERT_90: "90",
    }
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def arabic_key(self) -> str:
        """Get Arabic label for this setting key."""
        key_map = {
            self.KEY_PHARMACY_NAME: "اسم الصيدلية",
            self.KEY_PHARMACY_ADDRESS: "عنوان الصيدلية",
            self.KEY_PHARMACY_PHONE: "رقم الهاتف",
            self.KEY_PHARMACY_LOGO: "شعار الصيدلية",
            self.KEY_INVOICE_FOOTER: "فوتر الفاتورة",
            self.KEY_LOW_STOCK_THRESHOLD: "حد تنبيه نقص المخزون",
            self.KEY_EXPIRY_ALERT_30: "تنبيه الانتهاء خلال 30 يوماً",
            self.KEY_EXPIRY_ALERT_60: "تنبيه الانتهاء خلال 60 يوماً",
            self.KEY_EXPIRY_ALERT_90: "تنبيه الانتهاء خلال 90 يوماً",
        }
        return key_map.get(self.key, self.key)
    
    @property
    def arabic_value(self) -> str:
        """Get Arabic display value."""
        return self.value or ""
    
    def __repr__(self):
        return f"<Setting {self.key}>"