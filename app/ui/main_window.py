"""Main application window with Arabic RTL interface and role-based navigation."""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QSizePolicy, QMessageBox, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, QPoint, QEasingCurve
from PySide6.QtGui import QFont, QColor, QIcon, QCursor

from app.database import get_session, close_session
from app.database.Models import User, Role
from app.core.security import verify_password
from app.core.config import BASE_DIR, Permissions
from app.ui.dashboard.dashboard import Dashboard
from app.ui.inventory.inventory_screen import InventoryScreen
from app.ui.pos.pos_screen import POSScreen
from app.ui.purchases.purchases_screen import PurchasesScreen
from app.ui.suppliers.suppliers_screen import SuppliersScreen
from app.ui.users.user_manager import UserManagementWindow
from app.ui.reports.reports_screen import ReportsScreen
from app.ui.settings.settings_screen import SettingsScreen


class SidebarButton(QPushButton):
    """Custom sidebar button with hover effects."""
    
    def __init__(self, text, icon=None, parent=None):
        super().__init__(text, parent)
        self.setFixedSize(200, 45)
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setStyleSheet("""
            QPushButton {
                text-align: left;
                padding: 10px 20px;
                color: #666666;
                font-size: 13px;
                font-weight: 500;
                border: none;
                border-radius: 6px;
                margin: 4px 12px;
                background: transparent;
            }
            QPushButton:hover {
                color: #2c3e50;
                background-color: #f0f0f0;
            }
            QPushButton#active {
                color: #27ae60;
                background-color: #e8f4fd;
            }
        """)
        self.setObjectName("sidebarButton")


class MainWindow(QMainWindow):
    """Main application window with role-based sidebar."""
    
    logout_requested = None  # Will be set externally
    
    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self.user = user
        self.init_ui()
        self.setup_connections()
        self.load_role_permissions()
    
    def init_ui(self):
        """Initialize the main window UI."""
        self.setWindowTitle(f"نظام إدارة الصيدلية - {self.user.full_name if self.user else ''}")
        self.setMinimumSize(1200, 800)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f2f5;
            }
            QWidget#centralWidget {
                background-color: #f0f2f5;
            }
        """)
        
        # Central widget
        self.central_widget = QWidget()
        self.central_widget.setObjectName("centralWidget")
        self.setCentralWidget(self.central_widget)
        
        # Main layout (horizontal: sidebar + content)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # ============ SIDEBAR ============
        self.sidebar = QWidget()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(220)
        self.sidebar.setStyleSheet("""
            QWidget#sidebar {
                background-color: #2c3e50;
                border-right: 1px solid #34495e;
            }
        """)
        
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(12, 20, 12, 20)
        sidebar_layout.setSpacing(8)
        
        # Title bar in sidebar
        self.title_label = QLabel("نظام إدارة الصيدلية")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 18px;
                font-weight: bold;
                padding: 10px;
                background-color: #2c3e50;
                border-radius: 6px;
                margin: 5px 12px;
            }
        """)
        sidebar_layout.addWidget(self.title_label)
        
        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet("background-color: #34495e; margin: 5px 12px;")
        sidebar_layout.addWidget(divider)
        
        # Spacer
        sidebar_layout.addStretch()
        
        # Sidebar buttons - will be set based on permissions
        self.buttons = {}
        self.setup_sidebar_buttons(sidebar_layout)
        
        # Logout button at bottom
        self.logout_btn = QPushButton("تسجيل خروج")
        self.logout_btn.setFixedSize(200, 40)
        self.logout_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.logout_btn.setStyleSheet("""
            QPushButton {
                text-align: left;
                padding: 10px 20px;
                color: #e74c3c;
                font-size: 13px;
                font-weight: bold;
                border: 1px solid #e74c3c;
                border-radius: 6px;
                margin: 4px 12px;
                background: transparent;
            }
            QPushButton:hover {
                background-color: #faeaea;
            }
        """)
        self.logout_btn.clicked.connect(self.handle_logout)
        sidebar_layout.addWidget(self.logout_btn, 0, Qt.AlignBottom)
        
        # User info at bottom
        self.user_info = QLabel(f"مرحباً: {self.user.full_name if self.user else 'User'}")
        self.user_info.setAlignment(Qt.AlignCenter)
        self.user_info.setStyleSheet("""
            QLabel {
                color: #bdc3c7;
                font-size: 11px;
                padding: 5px;
                background-color: #2c3e50;
                border-radius: 4px;
                margin: 5px 12px;
            }
        """)
        sidebar_layout.addWidget(self.user_info)
        
        # Add sidebar to main layout (left side)
        self.main_layout.addWidget(self.sidebar)
        
        # ============ CONTENT AREA ============
        self.content_area = QWidget()
        self.content_area.setObjectName("contentArea")
        self.content_area.setStyleSheet("""
            QWidget#contentArea {
                background-color: #f0f2f5;
                margin: 0px;
            }
        """)
        
        content_layout = QVBoxLayout(self.content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Header bar
        self.header = QWidget()
        self.header.setFixedHeight(50)
        self.header.setStyleSheet("""
            QWidget#header {
                background-color: white;
                border-bottom: 1px solid #d0d0d0;
            }
        """)
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(20, 0, 20, 0)
        
        self.user_label = QLabel(f"المستخدم: {self.user.full_name if self.user else 'User'}")
        self.user_label.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                font-size: 13px;
                font-weight: bold;
            }
        """)
        header_layout.addWidget(self.user_label)
        
        # Window title
        self.window_title = QLabel("لوحة التحكم")
        self.window_title.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                font-size: 13px;
                margin-left: 20px;
            }
        """)
        header_layout.addWidget(self.window_title)
        
        header_layout.addStretch()
        content_layout.addWidget(self.header)
        
        # Content stacked widget
        self.stacked_widget = QWidget()
        self.stacked_layout = QVBoxLayout(self.stacked_widget)
        self.stacked_layout.setContentsMargins(0, 0, 0, 0)
        self.stacked_layout.setSpacing(0)
        
        # Initialize all screens
        self.screens = {}
        self.init_screens()
        
        # Add stacked widget to content layout
        content_layout.addWidget(self.stacked_widget, 1)
        
        # Add content area to main layout (right side)
        self.main_layout.addWidget(self.content_area, 1)
        
        # Set default dashboard
        self.switch_screen("dashboard")
    
    def setup_sidebar_buttons(self, layout):
        """Setup sidebar buttons based on user permissions."""
        from app.database.Models import Role as RoleModel
        
        # Define available menus based on roles
        menu_config = {
            "dashboard": {
                "text": "لوحة التحكم",
                "visible_roles": [Role.ADMIN, Role.MANAGER, Role.CASHIER],
            },
            "inventory": {
                "text": "المخزون",
                "visible_roles": [Role.ADMIN, Role.MANAGER],
            },
            "pos": {
                "text": "نقطة البيع",
                "visible_roles": [Role.ADMIN, Role.MANAGER, Role.CASHIER],
            },
            "purchases": {
                "text": "عمليات الشراء",
                "visible_roles": [Role.ADMIN, Role.MANAGER],
            },
            "suppliers": {
                "text": "الموردين",
                "visible_roles": [Role.ADMIN, Role.MANAGER],
            },
            "users": {
                "text": "إدارة المستخدمين",
                "visible_roles": [Role.ADMIN],
            },
            "reports": {
                "text": "التقارير",
                "visible_roles": [Role.ADMIN, Role.MANAGER],
            },
            "settings": {
                "text": "الإعدادات",
                "visible_roles": [Role.ADMIN],
            },
        }
        
        # Add buttons for roles this user has
        if self.user and self.user.role:
            user_role_name = self.user.role.name
            
            for key, config in menu_config.items():
                if user_role_name in config["visible_roles"]:
                    btn = SidebarButton(config["text"])
                    # Store reference and connect
                    self.buttons[key] = btn
                    btn.clicked.connect(lambda checked, k=key: self.switch_screen(k))
                    layout.addWidget(btn)
    
    def init_screens(self):
        """Initialize all screen widgets."""
        from app.ui.dashboard.dashboard import Dashboard
        from app.ui.inventory.inventory_screen import InventoryScreen
        from app.ui.pos.pos_screen import POSScreen
        from app.ui.purchases.purchases_screen import PurchasesScreen
        from app.ui.suppliers.suppliers_screen import SuppliersScreen
        from app.ui.reports.reports_screen import ReportsScreen
        from app.ui.settings.settings_screen import SettingsScreen
        
        # Create all screens
        self.screens["dashboard"] = Dashboard(self.user)
        self.screens["inventory"] = InventoryScreen(self.user)
        self.screens["pos"] = POSScreen(self.user)
        self.screens["purchases"] = PurchasesScreen(self.user)
        self.screens["suppliers"] = SuppliersScreen(self.user)
        self.screens["users"] = UserManagementWindow(self.user, self)  # Pass main window for access
        self.screens["reports"] = ReportsScreen(self.user)
        self.screens["settings"] = SettingsScreen(self.user)
    
    def switch_screen(self, screen_key):
        """Switch to the specified screen."""
        if screen_key not in self.screens:
            print(f"Screen not found: {screen_key}")
            return
        
        # Update button states
        for key, btn in self.buttons.items():
            if key == screen_key:
                btn.setObjectName("active")
                btn.style().unpolish(btn)
                btn.style().polish(btn)
            else:
                btn.setObjectName("")
                btn.style().unpolish(btn)
                btn.style().polish(btn)
        
        # Update window title
        screen_names = {
            "dashboard": "لوحة التحكم",
            "inventory": "المخزون",
            "pos": "نقطة البيع",
            "purchases": "عمليات الشراء",
            "suppliers": "الموردين",
            "users": "إدارة المستخدمين",
            "reports": "التقارير",
            "settings": "الإعدادات",
        }
        self.window_title.setText(screen_names.get(screen_key, "لوحة التحكم"))
        
        # Update the stacked widget
        # Remove existing widget
        while self.stacked_layout.count():
            item = self.stacked_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
        
        # Add new screen
        screen = self.screens[screen_key]
        self.stacked_layout.addWidget(screen)
        self.stacked_layout.setCurrentWidget(screen)
        
        # Update the window title based on user role
        if self.user:
            self.setWindowTitle(f"نظام إدارة الصيدلية - {self.user.full_name}")
    
    def handle_logout(self):
        """Handle user logout."""
        reply = QMessageBox.question(
            self,
            "تسجيل الخروج",
            "هل تريد تسجيل الخروج من النظام؟",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Create audit log
            try:
                from app.database import get_session, close_session
                from app.database.Models import AuditLog
                from datetime import datetime
                
                session = get_session()
                audit = AuditLog(
                    user_id=self.user.id,
                    action="user_logout",
                    table_name="users",
                    record_id=self.user.id,
                    old_value=None,
                    new_value=f"User logged out at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                )
                session.add(audit)
                session.commit()
                close_session()
            except Exception as e:
                print(f"Error creating audit log: {e}")
            
            self.close()
            # Emit logout signal
            if self.logout_requested:
                self.logout_requested()
    
    def load_role_permissions(self):
        """Load and verify user role permissions."""
        if not self.user:
            return
        
        # Update user info
        self.user_info.setText(f"مرحباً: {self.user.full_name}")
        
        # Update window title
        self.setWindowTitle(f"نظام إدارة الصيدلية - {self.user.full_name}")
        
        # Print permissions for debugging
        print(f"User: {self.user.username} ({self.user.full_name})")
        print(f"Role: {self.user.role.name if self.user.role else 'none'}")
        
        # Check specific permissions
        if self.user.role:
            perm_names = [p.name for p in self.user.role.permissions]
            print(f"Permissions: {perm_names}")
            
            # Enable/disable features based on permissions
            has_admin_perm = "users_manage" in perm_names
            has_sales_perm = "sales_view" in perm_names
            has_inventory_perm = "inventory_view" in perm_names
            
            print(f"Admin manage: {has_admin_perm}")
            print(f"Sales view: {has_sales_perm}")
            print(f"Inventory view: {has_inventory_perm}")


def main():
    """Main application entry point."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))
    
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QFontDatabase
    
    from app.core.config import BASE_DIR, APP_NAME, APP_VERSION
    from app.database import init_db, get_session, close_session
    from app.ui.login.login_screen import LoginScreen
    from app.ui.main_window import MainWindow
    
    def setup_arabic_font():
        font_dir = BASE_DIR / "assets" / "fonts"
        if font_dir.exists():
            font_files = list(font_dir.glob("*.ttf")) + list(font_dir.glob("*.TTF"))
            for font_file in font_files:
                font_id = QFontDatabase.addApplicationFont(str(font_file))
                if font_id >= 0:
                    return True
        from PySide6.QtGui import QFontDatabase as QFD
        fid = QFD.addApplicationFont("")
        families = QFD.applicationFontFamilies(fid)
        return bool(families)
    
    def ensure_database_and_admin():
        init_db()
        session = get_session()
        try:
            admin = session.query(User).filter(User.username == "admin").first()
            if admin is None:
                from app.database.Models import Role as RoleModel
                admin_role = session.query(RoleModel).filter(RoleModel.name == "admin").first()
                if not admin_role:
                    admin_role = RoleModel(
                        name="admin",
                        description="Full system access - Administrator",
                        is_default=True,
                        is_active=True
                    )
                    session.add(admin_role)
                    session.flush()
                default_admin = User(
                    full_name="المدير العام",
                    username="admin",
                    password_hash=hash_password("admin123"),
                    role_id=admin_role.id,
                    is_active=True,
                )
                session.add(default_admin)
                session.commit()
                print("DEFAULT ADMIN ACCOUNT CREATED")
                print("Username: admin")
                print("Password: admin123")
                print("IMPORTANT: Change the default password after first login!")
        except Exception as e:
            session.rollback()
            print(f"Error creating admin: {e}")
        finally:
            close_session()
    
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("Pharmacy Management")
    
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        Qt.ApplicationAttribute = getattr(Qt, 'AA_EnableHighDpiScaling')
        app.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
        app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    
    setup_arabic_font()
    app.setLayoutDirection(Qt.RightToLeft)
    
    ensure_database_and_admin()
    
    # Show login screen first
    login_screen = LoginScreen()
    
    def on_login_successful(user):
        login_screen.hide()
        main_window = MainWindow(user=user)
        main_window.logout_requested = lambda: login_screen.show()
        main_window.show()
    
    def on_login_failed():
        QMessageBox.warning(None, "تنبيه", "فشل محاولة登录، يرجى التحقق من البيانات")
    
    login_screen.login_successful.connect(on_login_successful)
    login_screen.login_failed.connect(on_login_failed)
    login_screen.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()