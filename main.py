#!/usr/bin/env python3
"""Pharmacy Management System - Main Application Entry Point."""

import sys
from pathlib import Path

# Add the project directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFontDatabase

from app.core.config import BASE_DIR, APP_NAME, APP_VERSION
from app.database import init_db, get_session, close_session, engine
from app.database.Models import User, Role
from app.core.security import hash_password
from app.ui.login.login_screen import LoginScreen


def setup_arabic_font():
    """Setup Arabic font support for the application."""
    font_dir = BASE_DIR / "assets" / "fonts"
    if font_dir.exists():
        font_files = list(font_dir.glob("*.ttf")) + list(font_dir.glob("*.TTF"))
        for font_file in font_files:
            font_id = QFontDatabase.addApplicationFont(str(font_file))
            if font_id >= 0:
                print(f"Loaded font: {font_file.name} (ID: {font_id})")
                return True
    
    # Fallback: check for system Arabic fonts
    from PySide6.QtGui import QFontDatabase as QFD
    fid = QFD.addApplicationFont("")
    families = QFD.applicationFontFamilies(fid)
    if families:
        print(f"Using system Arabic font")
        return True
    
    print("No Arabic font found, using default")
    return False


def main():
    """Main application entry point."""
    # Initialize Qt Application
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("Pharmacy Management")
    
    # Enable high DPI scaling
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        Qt.ApplicationAttribute = getattr(Qt, 'AA_EnableHighDpiScaling')
        app.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
        app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    
    # Setup Arabic font support
    setup_arabic_font()
    
    # Set RTL layout direction as default
    app.setLayoutDirection(Qt.RightToLeft)
    
    # Initialize database (create tables if not exist)
    print("Initializing database...")
    try:
        init_db()
        print("Database tables created successfully")
    except Exception as e:
        print(f"Database initialization note: {type(e).__name__}")
    
    # Show login screen
    print("Showing login screen...")
    login_screen = LoginScreen()
    
    # Connect login signals to main window setup
    def on_login_successful(user):
        """Handle successful login - show main window."""
        print(f"Login successful for user: {user.username} ({user.full_name})")
        login_screen.hide()
        
        # Create and show main window
        from app.ui.main_window import MainWindow
        main_window = MainWindow(user=user)
        main_window.show()
        
        # Connect logout to close main window
        def on_logout():
            main_window.close()
            # Show login screen again
            from app.ui.login.login_screen import LoginScreen
            login_screen = LoginScreen()
            login_screen.login_successful.connect(on_login_successful)
            login_screen.show()
        
        main_window.logout_requested.connect(on_logout)
    
    def on_login_failed():
        """Handle failed login."""
        print("Login failed")
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.warning(None, "تنبيه", "اسم المستخدم أو كلمة المرور غير صحيحة، يرجى التحقق منهما")
    
    login_screen.login_successful.connect(on_login_successful)
    login_screen.login_failed.connect(on_login_failed)
    login_screen.show()
    
    # Run application
    sys.exit(app.exec())


if __name__ == "__main__":
    main()