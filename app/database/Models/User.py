"""User model for authentication and account management."""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.database.base import Base, AuditMixin
from app.core.security import hash_password, verify_password, get_password_hash_info


class User(Base, AuditMixin):
    """User model for system authentication."""
    __tablename__ = "users"
    
    # Core fields
    id = Column(Integer, primary_key=True, comment="Unique user ID")
    full_name = Column(String(100), nullable=False, comment="User's full name")
    username = Column(String(50), unique=True, nullable=False, comment="Unique username for login")
    password_hash = Column(String(128), nullable=False, comment="Argon2 password hash")
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False, comment="Assigned role")
    is_active = Column(Boolean, default=True, nullable=False, comment="User account status")
    
    # Timestamps
    created_at = Column(
        DateTime(timezone=True), 
        nullable=False, 
        default=lambda: datetime.now(timezone.utc),
        comment="Account creation time"
    )
    last_login = Column(
        DateTime(timezone=True), 
        nullable=True, 
        comment="Last successful login time"
    )
    
    # Relationships
    role = relationship("Role", back_populates="users")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")
    
    # Constants
    PASSWORD_MIN_LENGTH = 6
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    def set_password(self, password: str):
        """Hash and set the password."""
        if len(password) < self.PASSWORD_MIN_LENGTH:
            raise ValueError(f"Password must be at least {self.PASSWORD_MIN_LENGTH} characters")
        self.password_hash = hash_password(password)
    
    def check_password(self, password: str) -> bool:
        """Verify a password against the stored hash."""
        return verify_password(password, self.password_hash)
    
    def get_password_info(self) -> dict:
        """Get password hash information."""
        return get_password_hash_info(self.password_hash)
    
    def deactivate(self):
        """Deactivate the user account."""
        self.is_active = False
        self.updated_at = datetime.now(timezone.utc)
    
    def activate(self):
        """Activate the user account."""
        self.is_active = True
        self.updated_at = datetime.now(timezone.utc)
    
    def __repr__(self):
        return f"<User {self.username} ({self.full_name})>"
    
    @property
    def role_name(self) -> str:
        """Get the user's role name."""
        if self.role:
            return self.role.name
        return "none"
    
    @property
    def permissions_list(self) -> list:
        """Get list of permission names for this user."""
        if self.role:
            return [p.name for p in self.role.permissions]
        return []
    
    def has_permission(self, permission_name: str) -> bool:
        """
        Check if this user has a specific permission.
        
        Args:
            permission_name: Name of the permission to check
            
        Returns:
            True if the user has the permission
        """
        return permission_name in self.permissions_list