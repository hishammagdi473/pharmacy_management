"""Dashboard screen showing pharmacy statistics and alerts."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame,
    QLabel, QPushButton, QSizePolicy, QTableView, QHeaderView
)
from PySide6.QtCore import Qt, QSize, QTimer, QDate, QRegularExpression
from PySide6.QtGui import QFont, QColor, QPalette, QCursor

from app.database import get_session, close_session
from app.database.Models import User, Medicine, MedicineBatch, Category, SalesReturn
from app.core.constants import BaseUnit, ExpiryAlertThreshold, MovementType
from app.core.config import BASE_DIR


class Dashboard(QWidget):
    """Dashboard screen showing pharmacy statistics and alerts."""
    
    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self.user = user
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Initialize the dashboard UI."""
        self.setStyleSheet("""
            QWidget {
                font-family: 'Cairo', 'Tajawal', sans-serif;
                background-color: #f0f2f5;
            }
            QTableView {
                border: 1px solid #d0d0d0;
                border-radius: 4px;
                background-color: white;
                font-size: 11px;
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 6px;
                font-weight: bold;
                font-size: 10px;
            }
            QLabel {
                font-family: 'Cairo', 'Tajawal', sans-serif;
                color: #2c3e50;
            }
            QPushButton {
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #e8e6e3;
            }
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Header with user info
        header_layout = QHBoxLayout()
        header_layout.setSpacing(20)
        
        self.user_label = QLabel(f"مرحباً، {self.user.full_name if self.user else 'User'}")
        self.user_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        
        self.logout_btn = QPushButton("Logout")
        self.logout_btn.clicked.connect(self.logout)
        
        header_layout.addStretch()
        header_layout.addWidget(self.user_label)
        header_layout.addWidget(self.logout_btn)
        
        main_layout.addLayout(header_layout)
        
        # Statistics cards
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)
        
        # Card 1: Total Medicines
        self.medicines_card = self._create_stat_card("إجمالي الأدوية", "0", "#2c3e50")
        stats_layout.addWidget(self.medicines_card)
        
        # Card 2: Inventory Value
        self.inventory_card = self._create_stat_card("قيمة المخزون", "0 ج.م", "#e67e22")
        stats_layout.addWidget(self.inventory_card)
        
        # Card 3: Today's Sales
        self.sales_card = self._create_stat_card("مبيعات اليوم", "0 ج.م", "#27ae60")
        stats_layout.addWidget(self.sales_card)
        
        # Card 4: Today's Invoices
        self.invoices_card = self._create_stat_card("فواتير اليوم", "0", "#9b59b6")
        stats_layout.addWidget(self.invoices_card)
        
        main_layout.addLayout(stats_layout)
        
        # Alerts section
        alerts_layout = QVBoxLayout()
        alerts_label = QLabel("تنبيهات")
        alerts_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #e74c3c;")
        alerts_layout.addWidget(alerts_label)
        
        self.alerts_table = QTableView()
        self.alerts_table.setFixedHeight(150)
        alerts_layout.addWidget(self.alerts_table)
        
        main_layout.addLayout(alerts_layout)
        
        # Quick action buttons
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(15)
        
        self.inventory_btn = QPushButton("إدارة المخزون")
        self.pos_btn = QPushButton("نظام البيع")
        self.purchases_btn = QPushButton("عمليات الشراء")
        self.reports_btn = QPushButton("التقارير")
        
        self.inventory_btn.clicked.connect(self.open_inventory)
        self.pos_btn.clicked.connect(self.open_pos)
        self.purchases_btn.clicked.connect(self.open_purchases)
        self.reports_btn.clicked.connect(self.open_reports)
        
        actions_layout.addWidget(self.inventory_btn)
        actions_layout.addWidget(self.pos_btn)
        actions_layout.addWidget(self.purchases_btn)
        actions_layout.addWidget(self.reports_btn)
        
        main_layout.addLayout(actions_layout)
    
    def _create_stat_card(self, title, value, color):
        """Create a statistic card widget."""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 1px solid #d0d0d0;
                border-radius: 8px;
                padding: 15px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(5)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {color}; font-size: 12px;")
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-size: 24px; font-weight: bold; color: #2c3e50;")
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        return card
    
    def logout(self):
        """Handle logout."""
        from PySide6.QtWidgets import QMessageBox
        
        reply = QMessageBox.question(
            self,
            "تسجيل الخروج",
            "هل تريد تسجيل الخروج من النظام؟",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            from PySide6.QtWidgets import QApplication
            window = QApplication.activeWindow()
            # Return to login screen
            from app.ui.login.login_screen import LoginScreen
            login = LoginScreen()
            window.close()
            login.show()
    
    def open_inventory(self):
        """Open inventory management."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(self, "إدارة المخزون", "سيتم فتح إدارة المخزون")
    
    def open_pos(self):
        """Open POS system."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(self, "نظام البيع", "سيتم فتح نظام البيع")
    
    def open_purchases(self):
        """Open purchases module."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(self, "عمليات الشراء", "سيتم فتح عمليات الشراء")
    
    def open_reports(self):
        """Open reports module."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(self, "التقارير", "سيتم فتح التقارير")
    
    def load_data(self):
        """Load dashboard data from database."""
        session = get_session()
        try:
            from app.database.Models import Medicine as MedicineModel
            
            # Count total medicines
            medicines_count = session.query(MedicineModel).filter(MedicineModel.is_active == True).count()
            
            # Update medicines card
            # Find the value label in the card
            for child in self.medicines_card.findChildren(QLabel):
                if child.text().isdigit() or (child.text().replace('.', '', 1).isdigit() if '.' in child.text() else False):
                    child.setText(str(medicines_count))
                    break
            
            # In a full implementation, would calculate inventory value, today's sales, etc.
            
        except Exception as e:
            import traceback
            traceback.print_exc()
        finally:
            close_session()


def main():
    """Dashboard main function."""
    pass