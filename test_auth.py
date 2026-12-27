#!/usr/bin/env python3
"""Test authentication functionality."""

import sys
sys.path.insert(0, '.')

from app.database import init_db, get_session, close_session
from app.database.Models import User, Role
from app.core.security import hash_password, verify_password

def test_auth():
    # Initialize database
    init_db()
    
    session = get_session()
    try:
        # Check if admin exists
        admin = session.query(User).filter(User.username == "admin").first()
        print(f"Admin found: {admin}")
        if admin:
            print(f"Admin username: {admin.username}")
            print(f"Admin password_hash: {admin.password_hash[:20]}...")
            print(f"Admin is_active: {admin.is_active}")
            
            # Test password verification
            if admin.password_hash:
                test_pw = 'admin123'
                is_valid = verify_password(test_pw, admin.password_hash)
                print(f"Password 'admin123' valid: {is_valid}")
                
                # Test wrong password
                is_valid_wrong = verify_password('wrongpassword', admin.password_hash)
                print(f"Password 'wrongpassword' valid: {is_valid_wrong}")
        
    except Exception as e:
        import traceback
        print(f"Error: {type(e).__name__}: {e}")
        traceback.print_exc()
    finally:
        close_session()

if __name__ == "__main__":
    test_auth()