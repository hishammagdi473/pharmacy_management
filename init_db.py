#!/usr/bin/env python3
"""Database initialization script with default admin user creation."""

import sys
import os
from pathlib import Path

# Add the project directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import get_session, close_session, init_db, engine
from app.database.Models import Base, User, Role, role_permission
from app.database.Models.Role import Permission
from app.core.security import hash_password
from app.core.config import BASE_DIR


def create_default_admin():
    """Create the default admin account if it doesn't exist."""
    session = get_session()
    
    try:
        # Check if admin already exists
        existing_admin = session.query(User).filter(
            User.username == "admin"
        ).first()
        
        if existing_admin:
            print("Default admin account already exists.")
            close_session()
            return existing_admin
        
        # Create roles if they don't exist
        admin_role = session.query(Role).filter(Role.name == "admin").first()
        if not admin_role:
            admin_role = Role(
                name="admin",
                description="Full system access - Administrator",
                is_default=True,
                is_active=True
            )
            session.add(admin_role)
            session.flush()  # Get the ID
            print("Created admin role.")
        
        manager_role = session.query(Role).filter(Role.name == "manager").first()
        if not manager_role:
            manager_role = Role(
                name="manager",
                description="Manager with limited permissions",
                is_active=True
            )
            session.add(manager_role)
            session.flush()
            print("Created manager role.")
        
        cashier_role = session.query(Role).filter(Role.name == "cashier").first()
        if not cashier_role:
            cashier_role = Role(
                name="cashier",
                description="Cashier with POS permissions",
                is_active=True
            )
            session.add(cashier_role)
            session.flush()
            print("Created cashier role.")
        
        # Define permissions for admin role
        admin_permissions = [
            "users_manage", "settings_manage", "inventory_view",
            "inventory_edit", "purchase_view", "purchase_edit",
            "sales_view", "sales_edit", "reports_view",
            "backup_restore"
        ]
        
        for perm_name in admin_permissions:
            perm = session.query(Permission).filter(Permission.name == perm_name).first()
            if not perm:
                perm = Permission(name=perm_name, description=f"Permission: {perm_name}")
                session.add(perm)
                session.flush()
            
            # Assign permission to admin role
            existing_link = session.query(role_permission).filter(
                role_permission.c.role_id == admin_role.id,
                role_permission.c.permission_id == perm.id
            ).first()
            
            if not existing_link:
                session.execute(
                    role_permission.insert().values(
                        role_id=admin_role.id,
                        permission_id=perm.id
                    )
                )
        
        # Create default admin user
        default_admin_password = "admin123"  # Default password
        
        admin_user = User(
            full_name="المدير العام",
            username="admin",
            password_hash=hash_password(default_admin_password),
            role_id=admin_role.id,
            is_active=True,
        )
        
        session.add(admin_user)
        session.commit()
        
        print("=" * 60)
        print("DEFAULT ADMIN ACCOUNT CREATED SUCCESSFULLY")
        print("=" * 60)
        print(f"Username: admin")
        print(f"Password: {default_admin_password}")
        print("IMPORTANT: Change the default password after first login!")
        print("=" * 60)
        
        return admin_user
        
    except Exception as e:
        session.rollback()
        print(f"Error creating default admin: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        close_session()


def initialize_database():
    """Initialize the database with all tables."""
    print("Creating database tables...")
    init_db()
    
    # Verify tables were created
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"Tables created: {len(tables)}")
    for table in sorted(tables):
        print(f"  - {table}")
    
    # Create default admin
    print("\nCreating default admin account...")
    admin = create_default_admin()
    
    print("\nDatabase initialization complete!\n")
    return admin


if __name__ == "__main__":
    admin = initialize_database()
    sys.exit(0)