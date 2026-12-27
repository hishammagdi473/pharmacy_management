"""AuditLog model for tracking system operations."""

from sqlalchemy import (
    Column, Integer, String, Text, DateTime, 
    ForeignKey, Index
)
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin
from app.core.security import AuditAction


class AuditLog(Base, TimestampMixin):
    """Audit log model for tracking system operations."""
    __tablename__ = "audit_logs"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique audit log ID")
    user_id = Column(
        Integer, 
        ForeignKey("users.id"), 
        nullable=True
    )
    action = Column(
        String(30), 
        nullable=False
    )
    table_name = Column(
        String(50), 
        nullable=False
    )
    record_id = Column(
        Integer, 
        nullable=True
    )
    old_value = Column(
        Text, 
        nullable=True
    )
    new_value = Column(
        Text, 
        nullable=True
    )
    ip_address = Column(
        String(45), 
        nullable=True
    )
    user_agent = Column(
        String(255), 
        nullable=True
    )
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    # Indexes for performance
    __table_args__ = (
        Index("ix_audit_logs_user", "user_id"),
        Index("ix_audit_logs_action", "action"),
        Index("ix_audit_logs_table", "table_name"),
        Index("ix_audit_logs_date", "created_at"),
        Index("ix_audit_logs_user_date", "user_id", "created_at"),
    )
    
    # Constants
    ACTION_CHOICES = [
        (AuditAction.LOGIN, "Login"),
        (AuditAction.LOGOUT, "Logout"),
        (AuditAction.USER_CREATE, "User Create"),
        (AuditAction.USER_UPDATE, "User Update"),
        (AuditAction.USER_DEACTIVATE, "User Deactivate"),
        (AuditAction.MEDICINE_CREATE, "Medicine Create"),
        (AuditAction.MEDICINE_UPDATE, "Medicine Update"),
        (AuditAction.MEDICINE_DELETE, "Medicine Delete"),
        (AuditAction.BATCH_CREATE, "Batch Create"),
        (AuditAction.BATCH_UPDATE, "Batch Update"),
        (AuditAction.PURCHASE_CREATE, "Purchase Create"),
        (AuditAction.SALE_CREATE, "Sale Create"),
        (AuditAction.RETURN_CREATE, "Return Create"),
        (AuditAction.SETTINGS_UPDATE, "Settings Update"),
        (AuditAction.BACKUP_CREATE, "Backup Create"),
        (AuditAction.BACKUP_RESTORE, "Backup Restore"),
    ]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    @property
    def action_arabic(self) -> str:
        """Get Arabic description of action."""
        action_map = {
            AuditAction.LOGIN: "تسجيل دخول",
            AuditAction.LOGOUT: "تسجيل خروج",
            AuditAction.USER_CREATE: "إنشاء مستخدم",
            AuditAction.USER_UPDATE: "تحديث مستخدم",
            AuditAction.USER_DEACTIVATE: "تعطيل مستخدم",
            AuditAction.MEDICINE_CREATE: "إضافة دواء",
            AuditAction.MEDICINE_UPDATE: "تحديث دواء",
            AuditAction.MEDICINE_DELETE: "حذف دواء",
            AuditAction.BATCH_CREATE: "إضافة دفعة",
            AuditAction.BATCH_UPDATE: "تحديث دفعة",
            AuditAction.PURCHASE_CREATE: "إضافة عملية شراء",
            AuditAction.SALE_CREATE: "فاتورة بيع",
            AuditAction.RETURN_CREATE: "إرجاع بيع",
            AuditAction.SETTINGS_UPDATE: "تحديث إعدادات",
            AuditAction.BACKUP_CREATE: "إنشاء نسخة احتياطية",
            AuditAction.BACKUP_RESTORE: "استعادة نسخة احتياطية",
        }
        return action_map.get(self.action, self.action)
    
    def __repr__(self):
        return f"<AuditLog {self.action} - {self.table_name} (ID: {self.record_id})>"