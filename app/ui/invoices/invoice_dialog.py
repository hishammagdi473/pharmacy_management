"""Invoice detail dialog."""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLabel, QTextEdit,
    QDialogButtonBox, QMessageBox
)
from PySide6.QtCore import Qt


class InvoiceDialog(QDialog):
    """Dialog for displaying invoice details."""
    
    def __init__(self, parent=None, sale=None):
        super().__init__(parent)
        self.sale = sale
        self.init_ui()
    
    def init_ui(self):
        """Initialize the dialog UI."""
        if self.sale:
            self.setWindowTitle(f"تفاصيل الفاتورة رقم {self.sale.id}")
        else:
            self.setWindowTitle("فاتورة بيع")
        
        self.setFixedSize(600, 500)
        self.setStyleSheet("""
            QWidget {
                font-family: 'Cairo', 'Tajawal', sans-serif;
                background-color: #f8f9fa;
            }
            QLabel {
                font-size: 12px;
                color: #2c3e50;
            }
            QTextEdit {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                font-family: 'Cairo', 'Tajawal', sans-serif;
                font-size: 11px;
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
        
        # Form layout for invoice info
        form = QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(10)
        
        # Invoice info
        info_text = f"""
رقم الفاتورة: {self.sale.id if self.sale else 'N/A'}
التاريخ: {self.sale.created_at.strftime('%Y-%m-%d %H:%M') if self.sale else 'N/A'}
اسم الكاشير: {self.sale.cashier.full_name if self.sale and self.sale.cashier else 'Walk-in'}
طريقة الدفع: TBD
ملاحظات: TBD
        """
        
        self.info_label = QLabel(info_text)
        self.info_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        form.addRow("معلومات الفاتورة:", self.info_label)
        
        # Items list
        items_text = ""
        if self.sale and self.sale.items:
            for item in self.sale.items:
                items_text += f"""
- الدواء: {item.medicine.name if item.medicine else 'N/A'}
الباركود: {item.medicine.barcode if item.medicine and item.medicine.barcode else 'N/A'}
الكمية: {item.quantity}
السعر: {item.unit_price}
الإجمالي: {item.line_total}
-----------
"""
        else:
            items_text = "لا توجد عناصر في هذه الفاتورة"
        
        self.items_text = QTextEdit(items_text)
        self.items_text.setReadOnly(True)
        
        layout.addLayout(form)
        layout.addWidget(QLabel("عناصر الفاتورة:"))
        layout.addWidget(self.items_text)
        
        # Buttons
        from PySide6.QtWidgets import QDialogButtonBox, Qt
        button_box = QDialogButtonBox(
            QDialogButtonBox.Ok,
            Qt.Horizontal,
            self
        )
        button_box.accepted.connect(self.accept)
        
        layout.addWidget(button_box)


def main():
    """Invoice dialog main function."""
    pass