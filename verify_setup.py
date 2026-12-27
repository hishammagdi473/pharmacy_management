#!/usr/bin/env python3
"""Verify the pharmacy management system setup."""

import sys
from pathlib import Path

# Add project directory to path
sys.path.insert(0, str(Path(__file__).parent))

def check_file(path, description):
    """Check if a file exists and is not empty."""
    full_path = Path(path)
    if full_path.exists():
        size = full_path.stat().st_size
        if size > 0:
            print(f"OK: {description}: {path} ({size} bytes)")
            return True
        else:
            print(f"WARNING: {description}: {path} (empty file)")
            return False
    else:
        print(f"MISSING: {description}: {path} (file not found)")
        return False

def check_python_syntax():
    """Check Python files for syntax errors."""
    print("\nChecking Python syntax...")
    project_dir = Path(__file__).parent
    python_files = list(project_dir.rglob("*.py"))
    
    valid = 0
    errors = 0
    
    for f in python_files:
        try:
            compile(f.read_text(encoding="utf-8"), f, 'exec')
            valid += 1
        except SyntaxError as e:
            print(f"SYNTAX ERROR in {f}: {e}")
            errors += 1
        except UnicodeDecodeError as e:
            # File has non-UTF-8 characters, try latin-1
            try:
                compile(f.read_text(encoding="latin-1"), f, 'exec')
                print(f"OK (latin-1): {f} (has special characters)")
                valid += 1
            except:
                print(f"READ ERROR in {f}: {e}")
                errors += 1
    
    print(f"Python syntax check: {valid} valid, {errors} errors")
    return errors == 0

def main():
    print("=" * 60)
    print("PHARMACY MANAGEMENT SYSTEM - SETUP VERIFICATION")
    print("=" * 60)
    
    # Check required files
    print("\n--- Checking required files ---")
    
    required_files = [
        ("requirements.txt", "Dependencies"),
        ("app/core/config.py", "Configuration"),
        ("app/core/security.py", "Security utilities"),
        ("app/core/constants.py", "Constants"),
        ("app/database/connection.py", "Database connection"),
        ("app/database/__init__.py", "Database module"),
        ("app/database/models/__init__.py", "Models package"),
        ("app/database/Models/__init__.py", "Models package root"),
        ("app/database/Models/role.py", "Role model"),
        ("app/database/Models/User.py", "User model"),
        ("app/database/Models/category.py", "Category model"),
        ("app/database/Models/medicine.py", "Medicine model"),
        ("app/database/Models/medicine_batches.py", "Batch model"),
        ("app/database/Models/supplier.py", "Supplier model"),
        ("app/database/Models/purchase.py", "Purchase model"),
        ("app/database/Models/purchase_item.py", "Purchase item model"),
        ("app/database/Models/sale.py", "Sale model"),
        ("app/database/Models/sale_item.py", "Sale item model"),
        ("app/database/Models/setting.py", "Settings model"),
        ("app/database/Models/audit_log.py", "Audit log model"),
        ("alembic.ini", "Alembic config"),
        ("alembic/env.py", "Alembic env"),
        ("alembic/script.py.mako", "Alembic script template"),
        ("alembic/versions", "Alembic versions directory"),
        ("main.py", "Main entry point"),
        ("app/ui/login/login_screen.py", "Login screen"),
    ]
    
    all_ok = True
    for path, desc in required_files:
        if not check_file(path, desc):
            all_ok = False
    
    # Check Python syntax
    syntax_ok = check_python_syntax()
    if not syntax_ok:
        all_ok = False
    
    # Summary
    print("\n" + "=" * 60)
    if all_ok and syntax_ok:
        print("VERIFICATION PASSED - Setup is complete!")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run: python main.py")
        print("3. Login with: admin / admin123")
        print("4. Change default password immediately!")
    else:
        print("VERIFICATION FAILED - Please fix the issues above")
        print("=" * 60)
        sys.exit(1)

if __name__ == "__main__":
    main()