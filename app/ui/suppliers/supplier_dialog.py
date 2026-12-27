"""Supplier add/edit dialog."""

from PySide6.QtWidgets import (
    QDialog, QFormLayout, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QComboBox, QDateEdit, QSpinBox,
    QDialogButtonBox, QMessageBox, QGroupBox
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QCursor

from app.database import get_session, close_session
from app.database.Models import Supplier as SupplierModel


class SupplierDialog(QDialog):
    """Dialog for adding/editing supplier."""
    
    def __init__(self, parent=None, mode="add", supplier=None, user=None, session=None):
        super().__init__(parent)
        self.mode = mode
        self.supplier = supplier
        self.user = user
        self.session = session or get_session()
        self.init_ui()
    
    def init_ui(self):
        """Initialize the dialog UI."""
        if self.mode == "add":
            self.setWindowTitle("إضافة مورد جديد")
        else:
            self.setWindowTitle("تعديل بيانات المورد")
        
        self.setFixedSize(450, 350)
        self.setStyleSheet("""
            QWidget {
                font-family: 'Cairo', 'Tajawal', sans-serif;
                background-color: #f8f9fa;
            }
            QLabel {
                font-size: 12px;
                color: #2c3e50;
                margin: 5px 0px;
            }
            QLineEdit {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                font-size: 12px;
                margin: 4px 0px;
            }
            QTextEdit {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                font-size: 12px;
                margin: 4px 0px;
            }
            QComboBox {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                font-size: 12px;
                min-width: 200px;
            }
            QDateEdit {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px;
                font-size: 12px;
            }
            QDialogButtonBox {
                button-box {
                    border: none;
                }
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Form group
        form = QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(10)
        
        # Supplier name
        self.name_field = QLineEdit()
        self.name_field.setPlaceholderText("اسم المورد (required)")
        form.addRow(QLabel("اسم المورد：*"), self.name_field)
        
        # Phone
        self.phone_field = QLineEdit()
        self.phone_field.setPlaceholderText("هاتف الاتصال")
        form.addRow(QLabel("الهاتف:"), self.phone_field)
        
        # Email
        self.email_field = QLineEdit()
        self.email_field.setPlaceholderText("البريد الإلكتروني")
        form.addRow(QLabel("البريد الإلكتروني:"), self.email_field)
        
        # Address
        self.address_field = QTextEdit()
        self.address_field.setPlaceholderText("العنوان")
        self.address_field.setFixedHeight(80)
        form.addRow(QLabel("العنوان:"), self.address_field)
        
        # Notes
        self.notes_field = QTextEdit()
        self.notes_field.setPlaceholderText("ملاحظات (اختياري)")
        self.notes_field.setFixedHeight(80)
        form.addRow(QLabel("ملاحظات:"), self.notes_field)
        
        layout.addLayout(form)
        
        # Buttons
        from PySide6.QtWidgets import QDialogButtonBox, Qt
        button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal,
            self
        )
        button_box.button(QDialogButtonBox.Ok).setObjectName("btn_ok")
        button_box.button(QDialogButtonBox.Cancel).setObjectName("btn_cancel")
        
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        
        layout.addWidget(button_box)
        
        # Load existing data if editing
        if self.mode == "edit" and self.supplier:
            self.load_existing_supplier()
    
    def load_existing_supplier(self):
        """Load existing supplier data for editing."""
        from app.database.Models import Supplier as SupplierModel
        sup = self.session.query(SupplierModel).filter(SupplierModel.id == self.supplier.id).first()
        if sup:
            self.name_field.setText(sup.name or "")
            self.phone_field.setText(sup.phone or "")
            self.email_field.setText(sup.email or "")
            self.address_field.setText(sup.address or "")
            self.notes_field.setText(sup.notes or "")
    
    def get_data(self):
        """Get supplier data from dialog."""
        return {
            "name": self.name_field.text().strip(),
            "phone": self.phone_field.text().strip() or None,
            "email": self.email_field.text().strip() or None,
            "address": self.address_field.toPlainText().strip() or None,
            "notes": self.notes_field.toPlainText().strip() or None,
        }
    
    def validate_data(self):
        """Validate dialog data."""
        if not self.name_field.text().strip():
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "تنبيه", "يجب إدخال اسم المورد")
            return False
        
        return True