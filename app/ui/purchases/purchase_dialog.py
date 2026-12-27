"""Purchase add/edit dialog."""

from PySide6.QtWidgets import (
    QDialog, QFormLayout, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox, QSpinBox,
    QTextEdit, QDialogButtonBox, QMessageBox, QGroupBox
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QCursor

from app.database import get_session, close_session
from app.database.Models import Purchase as PurchaseModel, Supplier, Medicine, PurchaseItem


class PurchaseDialog(QDialog):
    """Dialog for adding/editing purchase."""
    
    def __init__(self, parent=None, mode="add", purchase_id=None, user=None, session=None):
        super().__init__(parent)
        self.mode = mode
        self.purchase_id = purchase_id
        self.user = user
        self.session = session or get_session()
        self.init_ui()
    
    def init_ui(self):
        """Initialize the dialog UI."""
        if self.mode == "add":
            self.setWindowTitle("إضافة عملية شراء جديدة")
        else:
            self.setWindowTitle("تعديل بيانات عملية الشراء")
        
        self.setFixedSize(550, 450)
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
            QDoubleSpinBox {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                font-size: 12px;
                min-width: 150px;
            }
            QSpinBox {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                font-size: 12px;
                min-width: 100px;
            }
            QTextEdit {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                font-size: 12px;
                margin: 4px 0px;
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
        
        # Purchase number
        self.purchase_number_field = QLineEdit()
        self.purchase_number_field.setPlaceholderText("رقم عملية الشراء (required)")
        form.addRow(QLabel("رقم عملية الشراء：*"), self.purchase_number_field)
        
        # Supplier
        self.supplier_combo = QComboBox()
        from app.database.Models import Supplier as SupplierModel
        from app.database import get_session as get_session_func
        s = get_session_func()
        suppliers = s.query(SupplierModel).all()
        s.close()
        for sup in suppliers:
            self.supplier_combo.addItem(sup.name or "اسم غير معروف", sup.id)
        
        form.addRow(QLabel("اسم المورد：*"), self.supplier_combo)
        
        # Date
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        form.addRow(QLabel("تاريخ العملية：*"), self.date_edit)
        
        # Invoice reference
        self.invoice_field = QLineEdit()
        self.invoice_field.setPlaceholderText("رقم riferimento الفاتورة (اختياري)")
        form.addRow(QLabel("Reference الفاتورة:"), self.invoice_field)
        
        # Total amount
        self.total_amount_spin = QDoubleSpinBox()
        self.total_amount_spin.setMaximum(1000000)
        self.total_amount_spin.setSingleStep(100)
        form.addRow(QLabel("إجمالي المبلغ：*"), self.total_amount_spin)
        
        # Paid amount
        self.paid_amount_spin = QDoubleSpinBox()
        self.paid_amount_spin.setMaximum(1000000)
        form.addRow(QLabel("المبلغ المدفوع:"), self.paid_amount_spin)
        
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
        if self.mode == "edit" and self.purchase_id:
            self.load_existing_purchase()
    
    def load_existing_purchase(self):
        """Load existing purchase data for editing."""
        from app.database.Models import Purchase as PurchaseModel
        from app.database.Models import PurchaseItem as PurchaseItemModel
        purchase = self.session.query(PurchaseModel).filter(PurchaseModel.id == self.purchase_id).first()
        if purchase:
            self.purchase_number_field.setText(purchase.purchase_number or "")
            # Supplier
            if purchase.supplier_id:
                idx = self.supplier_combo.findData(purchase.supplier_id)
                if idx >= 0:
                    self.supplier_combo.setCurrentIndex(idx)
            self.date_edit.setDate(purchase.created_at.date() if purchase.created_at else QDate.currentDate())
            self.invoice_field.setText(purchase.invoice_reference or "")
            self.total_amount_spin.setValue(float(purchase.total_amount) if purchase.total_amount else 0)
            self.paid_amount_spin.setValue(float(purchase.paid_amount) if purchase.paid_amount else 0)
            self.notes_field.setText(purchase.notes or "")
    
    def get_data(self):
        """Get purchase data from dialog."""
        return {
            "purchase_number": self.purchase_number_field.text().strip(),
            "supplier_id": self.supplier_combo.currentData(),
            "date": self.date_edit.date().toString(Qt.ISODate),
            "invoice_reference": self.invoice_field.text().strip() or None,
            "total_amount": float(self.total_amount_spin.value()),
            "paid_amount": float(self.paid_amount_spin.value()),
            "notes": self.notes_field.toPlainText().strip() or None,
        }
    
    def validate_data(self):
        """Validate dialog data."""
        if not self.purchase_number_field.text().strip():
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "تنبيه", "يجب إدخال رقم عملية الشراء")
            return False
        
        return True