"""Medicine add/edit dialog."""

from PySide6.QtWidgets import (
    QDialog, QFormLayout, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QCheckBox,
    QDialogButtonBox, QMessageBox, QGroupBox
)
from PySide6.QtCore import Qt, QRegularExpression
from PySide6.QtGui import QCursor

from app.database import get_session, close_session
from app.database.Models import Medicine as MedicineModel, Category
from app.core.security import hash_password
from app.core.config import BASE_DIR


class MedicineDialog(QDialog):
    """Dialog for adding/editing medicine."""
    
    def __init__(self, parent=None, mode="add", user=None, medicine_id=None, session=None):
        super().__init__(parent)
        self.mode = mode
        self.user = user
        self.medicine_id = medicine_id
        self.session = session or get_session()
        self.init_ui()
    
    def init_ui(self):
        """Initialize the dialog UI."""
        if self.mode == "add":
            self.setWindowTitle("إضافة دواء جديد")
        else:
            self.setWindowTitle("تعديل بيانات الدواء")
        
        self.setFixedSize(500, 450)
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
            QSpinBox, QDoubleSpinBox {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                font-size: 12px;
                min-width: 150px;
            }
            QGroupBox {
                font-size: 13px;
                font-weight: bold;
                color: #2c3e50;
                margin: 10px 0px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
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
        
        # Medicine name
        self.name_field = QLineEdit()
        self.name_field.setPlaceholderText("اسم الدواء (required)")
        form.addRow(QLabel("اسم الدواء：*"), self.name_field)
        
        # Generic name
        self.generic_field = QLineEdit()
        self.generic_field.setPlaceholderText("اسم المادة الفعالة (اختياري)")
        form.addRow(QLabel("اسم المادة الفعالة:"), self.generic_field)
        
        # Category
        self.category_combo = QComboBox()
        session = self.session
        categories = session.query(Category).all()
        for cat in categories:
            self.category_combo.addItem(cat.name or "فئة غيرknown", cat.id)
        
        form.addRow(QLabel("الفئة：*"), self.category_combo)
        
        # Manufacturer
        self.manufacturer_field = QLineEdit()
        self.manufacturer_field.setPlaceholderText("الشركة المصنعة")
        form.addRow(QLabel("الشركة المصنعة:"), self.manufacturer_field)
        
        # Description
        self.description_field = QLineEdit()
        self.description_field.setPlaceholderText("الوصف (اختياري)")
        form.addRow(QLabel("الوصف:"), self.description_field)
        
        # Base unit
        from app.core.constants import BaseUnit
        self.unit_combo = QComboBox()
        for unit in BaseUnit:
            self.unit_combo.addItem(unit, unit)
        
        form.addRow(QLabel("الوحدة الأساسية：*"), self.unit_combo)
        
        # Conversion factor
        self.conversion_spin = QDoubleSpinBox()
        self.conversion_spin.setValue(1.0)
        self.conversion_spin.setSingleStep(0.1)
        self.conversion_spin.setMaximum(1000.0)
        form.addRow(QLabel("عامل التحويل (إلى base unit):*"), self.conversion_spin)
        
        # Minimum stock
        self.min_stock_spin = QSpinBox()
        self.min_stock_spin.setValue(0)
        self.min_stock_spin.setMaximum(10000)
        form.addRow(QLabel("الحد الأدنى للمخزون：*"), self.min_stock_spin)
        
        # Generic name display
        self.generic_name_field = QLineEdit()
        self.generic_name_field.setPlaceholderText("اسم المادة الفعالة")
        form.addRow(QLabel("اسم المادة الفعالة:"), self.generic_name_field)
        
        # Barcode
        self.barcode_field = QLineEdit()
        self.barcode_field.setPlaceholderText("كود الشريط (اختياري, يجب أن يكون فريداً)")
        form.addRow(QLabel("كود الشريط:"), self.barcode_field)
        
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
        if self.mode == "edit" and self.medicine_id:
            self.load_existing_medicine()
    
    def load_existing_medicine(self):
        """Load existing medicine data for editing."""
        from app.database.Models import Medicine as MedicineModel
        medicine = self.session.query(MedicineModel).filter(MedicineModel.id == self.medicine_id).first()
        if medicine:
            self.name_field.setText(medicine.name or "")
            self.generic_field.setText(medicine.generic_name or "")
            
            # Category
            if medicine.category_id:
                idx = self.category_combo.findData(medicine.category_id)
                if idx >= 0:
                    self.category_combo.setCurrentIndex(idx)
            
            self.manufacturer_field.setText(medicine.manufacturer or "")
            self.description_field.setText(medicine.description or "")
            self.unit_combo.setCurrentText(medicine.base_unit or "Piece")
            self.conversion_spin.setValue(float(medicine.conversion_factor) if medicine.conversion_factor else 1.0)
            self.min_stock_spin.setValue(int(medicine.minimum_stock) if medicine.minimum_stock else 0)
            self.generic_name_field.setText(medicine.generic_name or "")
            self.barcode_field.setText(medicine.barcode or "")
    
    def get_data(self):
        """Get medicine data from dialog."""
        return {
            "name": self.name_field.text().strip(),
            "generic_name": self.generic_field.text().strip() or None,
            "category_id": self.category_combo.currentData(),
            "manufacturer": self.manufacturer_field.text().strip() or None,
            "description": self.description_field.text().strip() or None,
            "base_unit": self.unit_combo.currentText(),
            "conversion_factor": float(self.conversion_spin.value()),
            "minimum_stock": int(self.min_stock_spin.value()),
            "generic_name_display": self.generic_name_field.text().strip() or None,
            "barcode": self.barcode_field.text().strip() or None,
        }
    
    def validate_data(self):
        """Validate dialog data."""
        if not self.name_field.text().strip():
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "تنبيه", "يجب إدخال اسم الدواء")
            return False
        
        if float(self.conversion_spin.value()) <= 0:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "تنبيه", "عامل التحويل يجب أن يكون أكبر من صفر")
            return False
        
        return True