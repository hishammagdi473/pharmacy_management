"""Login screen for the Pharmacy Management System with Arabic RTL interface."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFrame
)
from PySide6.QtCore import Qt, Signal, QSize, QRegularExpression
from PySide6.QtGui import QFont, QPixmap, QIcon, QCursor, QColor

from app.database import get_session, close_session
from app.database.Models import User, Role
from app.core.security import verify_password, hash_password
from app.core.config import BASE_DIR


class LoginScreen(QWidget):
    """Login screen with Arabic RTL interface."""
    
    # Signals
    login_successful = Signal(object)  # Emits user object
    login_failed = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.user = None
        self.init_ui()
        self.setup_connections()
    
    def init_ui(self):
        """Initialize the login screen UI."""
        self.setWindowTitle("تسجيل الدخول - نظام إدارة الصيدلية")
        self.setFixedSize(400, 350)
        self.setStyleSheet(self._get_stylesheet())
        
        # Main layout (vertical)
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignCenter)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(40, 40, 40, 40)
        
        # Title
        title_label = QLabel("تسجيل الدخول")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 28px;
                font-weight: bold;
                color: #2c3e50;
                margin-bottom: 10px;
            }
        """)
        main_layout.addWidget(title_label)
        
        # Subtitle
        subtitle_label = QLabel("صيدلية النجاح")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #7f8c8d;
                margin-bottom: 30px;
            }
        """)
        main_layout.addWidget(subtitle_label)
        
        # Username field
        self.username_field = QLineEdit()
        self.username_field.setPlaceholderText("اسم المستخدم")
        self.username_field.setFixedHeight(40)
        self.username_field.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.username_field.setStyleSheet(self._get_input_style())
        main_layout.addWidget(self.username_field)
        
        # Password field
        self.password_field = QLineEdit()
        self.password_field.setPlaceholderText("كلمة المرور")
        self.password_field.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_field.setFixedHeight(40)
        self.password_field.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.password_field.setStyleSheet(self._get_input_style())
        main_layout.addWidget(self.password_field)
        
        # Login button
        self.login_button = QPushButton("دخول")
        self.login_button.setFixedHeight(45)
        self.login_button.setCursor(Qt.PointingHandCursor)
        self.login_button.setStyleSheet(self._get_button_style(primary=True))
        main_layout.addWidget(self.login_button, 0, Qt.AlignCenter)
        
        # Register button (for new users - admin only)
        self.register_button = QPushButton("تسجيل مستخدم جديد (مشرف)")
        self.register_button.setFixedHeight(35)
        self.register_button.setCursor(Qt.PointingHandCursor)
        self.register_button.setStyleSheet(self._get_button_style(primary=False))
        main_layout.addWidget(self.register_button, 0, Qt.AlignCenter)
        
        # Set tab order
        self.setTabOrder(self.username_field, self.password_field)
        self.setTabOrder(self.password_field, self.login_button)
        self.setTabOrder(self.login_button, self.register_button)
        
        # Apply RTL to all child widgets
        self.setLayoutDirection(Qt.RightToLeft)
    
    def _get_stylesheet(self):
        """Get the stylesheet for the login screen."""
        return """
            QWidget {
                background-color: #f8f9fa;
                font-family: 'Cairo', 'Tajawal', sans-serif;
            }
            QLineEdit {
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                padding: 10px 15px;
                background-color: white;
                selection-background-color: #3498db;
            }
            QLineEdit:focus {
                border-color: #3498db;
                background-color: #fafafa;
            }
            QLineEdit:disabled {
                background-color: #ecf0f1;
                color: #95a5a6;
            }
            QPushButton {
                border: none;
                border-radius: 8px;
                font-weight: bold;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #e8e6e3;
            }
            QPushButton:pressed {
                background-color: #d0d0d0;
            }
        """
    
    def _get_input_style(self):
        """Get input field style."""
        return """
            QLineEdit {
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                padding: 10px 15px;
                background-color: white;
                font-size: 13px;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border-color: #3498db;
                background-color: #fafafa;
            }
        """
    
    def _get_button_style(self, primary=True):
        """Get button style."""
        if primary:
            return """
                QPushButton {
                    background-color: #27ae60;
                    color: white;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #2ecc71;
                }
            """
        else:
            return """
                QPushButton {
                    background-color: #95a5a6;
                    color: white;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #7f8c8d;
                }
            """
    
    def setup_connections(self):
        """Setup signal connections."""
        self.login_button.clicked.connect(self.handle_login)
        self.register_button.clicked.connect(self.handle_register)
        self.username_field.returnPressed.connect(self.handle_login)
        self.password_field.returnPressed.connect(self.handle_login)
    
    def handle_login(self):
        """Handle login button click."""
        username = self.username_field.text().strip()
        password = self.password_field.text().strip()
        
        if not username or not password:
            QMessageBox.warning(
                self,
                "تنبيه",
                "يرجى إدخال اسم المستخدم وكلمة المرور"
            )
            return
        
        # Authenticate user
        try:
            session = get_session()
            
            user = session.query(User).filter(
                User.username == username,
                User.is_active == True
            ).first()
            
            close_session()
            
            if user and user.check_password(password):
                self.user = user
                self.login_successful.emit(user)
            else:
                QMessageBox.warning(
                    self,
                    "خطأ في登录",
                    "اسم المستخدم أو كلمة المرور غير صحيحة"
                )
                self.login_failed.emit()
                
        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(
                self,
                "خطأ",
                f"حدث خطأ أثناء تسجيل الدخول: {str(e)}"
            )
    
    def handle_register(self):
        """Handle register button click - should be restricted to admin."""
        # In a full implementation, this would open a registration dialog
        # and require admin credentials
        QMessageBox.information(
            self,
            "تنبيه",
            "يتم تسجيل المستخدم من قبل المشرف فقط"
        )