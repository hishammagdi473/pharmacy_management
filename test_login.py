#!/usr/bin/env python3
"""Test login functionality."""

import sys
sys.path.insert(0, '.')

from app.database import get_session, close_session, init_db, engine
from app.database.Models import User, Role
from app.core.security import hash_password

def test_login():
    # Initialize database
    init_db()
    
    session = get_session()
    try:
        # Check if admin exists
        admin = session.query(User).filter(User.username == "admin").first()
        print(f"Admin found: {admin}")
        print(f"Admin username: {admin.username if admin else 'None'}")
        print(f"Admin password_hash: {admin.password_hash if admin else 'None'}")
        print(f"Admin is_active: {admin.is_active if admin else 'None'}")
        
        # Check roles
        print(f"\nAll roles:")
        for role in session.query(Role).all():
            print(f"  - {role.name}: {role.description}")
            
    except Exception as e:
        import traceback
        print(f"Error: {type(e).__name__}: {e}")
        traceback.print_exc()
    finally:
        close_session()

if __name__ == "__main__":
    test_login()