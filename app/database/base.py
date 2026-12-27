"""Base model and common mixins for SQLAlchemy models."""

from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, 
    Numeric, ForeignKey, Index, Text, event
)
from sqlalchemy.orm import relationship, DeclarativeBase
from sqlalchemy.exc import SQLAlchemyError


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models using 2.0 style."""
    pass


# Common mixins


class TimestampMixin:
    """Mixin that adds created_at and updated_at timestamps."""
    created_at = Column(
        DateTime(timezone=True), 
        nullable=False, 
        default=lambda: datetime.now(timezone.utc),
        comment="Record creation timestamp"
    )
    updated_at = Column(
        DateTime(timezone=True), 
        nullable=False, 
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        comment="Last update timestamp"
    )


class SoftDeleteMixin:
    """Mixin that adds soft delete capability."""
    is_deleted = Column(Boolean, default=False, nullable=False, comment="Soft delete flag")
    deleted_at = Column(DateTime(timezone=True), nullable=True, comment="Deletion timestamp")


class StatusMixin:
    """Mixin that adds status field."""
    is_active = Column(Boolean, default=True, nullable=False, comment="Record active status")


class IDMixin:
    """Mixin that provides primary key."""
    id = Column(Integer, primary_key=True, autoincrement=True, comment="Primary key")


# Audit log mixin for tracking changes
class AuditMixin:
    """Mixin that provides audit trail capabilities."""
    
    @classmethod
    def create_audit_log(
        cls, 
        session, 
        user_id: int, 
        action: str, 
        table_name: str, 
        record_id: int,
        old_value: str = None,
        new_value: str = None
    ):
        """
        Create an audit log entry for a model operation.
        
        Args:
            session: Database session
            user_id: ID of the user performing the action
            action: The action type (e.g., 'create', 'update', 'delete')
            table_name: Name of the database table
            record_id: ID of the record affected
            old_value: Previous value(s) before change
            new_value: New value(s) after change
        """
        from app.database.models.audit_log import AuditLog
        
        audit_log = AuditLog(
            user_id=user_id,
            action=action,
            table_name=table_name,
            record_id=record_id,
            old_value=old_value,
            new_value=new_value,
            timestamp=datetime.now(timezone.utc),
        )
        session.add(audit_log)


# Helper function for creating indexed columns
def create_indexed_column(
    name: str, 
    table_name: str, 
    columns: list,
    unique: bool = False
):
    """
    Create an indexed column definition.
    
    Args:
        name: Index name
        table_name: Table name
        columns: List of column names to index
        unique: Whether the index is unique
        
    Returns:
        Index object
    """
    from sqlalchemy import Index
    
    index_name = f"ix_{table_name}_{name}"
    columns_expr = [String if col == "String" else Integer for col in columns]
    
    return Index(index_name, *columns, unique=unique)