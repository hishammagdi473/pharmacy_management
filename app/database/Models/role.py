"""Role and Permission models for authentication and authorization."""

from sqlalchemy import Column, Integer, String, Boolean, Table, ForeignKey
from sqlalchemy.orm import relationship

from app.database.base import Base


# Many-to-many relationship table between roles and permissions
role_permission = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id"), primary_key=True),
)


class Permission(Base):
    """Permission model defining system access rights."""
    __tablename__ = "permissions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False, comment="Permission name (e.g., 'users_manage')")
    description = Column(String(100), nullable=True, comment="Human-readable description")
    category = Column(String(30), nullable=True, comment="Permission category (admin, manager, cashier)")
    
    # Relationships
    roles = relationship("Role", secondary=role_permission, back_populates="permissions")
    
    def __repr__(self):
        return f"<Permission {self.name}>"


class Role(Base):
    """Role model defining user responsibilities and permissions."""
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(20), unique=True, nullable=False, comment="Role name (admin, manager, cashier)")
    description = Column(String(100), nullable=True, comment="Role description")
    is_default = Column(Boolean, default=False, nullable=False, comment="Is this the default role for new users")
    is_active = Column(Boolean, default=True, nullable=False, comment="Role is active")
    
    # Relationships
    users = relationship("User", back_populates="role")
    permissions = relationship("Permission", secondary=role_permission, back_populates="roles")
    
    def __repr__(self):
        return f"<Role {self.name}>"