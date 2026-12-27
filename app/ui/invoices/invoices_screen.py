"""Invoices management screen."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QFrame,
    QLineEdit, QPushButton, QMessageBox, QHeaderView, QDialog,
    QFormLayout, QDialogButtonBox, QLabel, QComboBox, QDateEdit,
    QDoubleSpinBox, QSpinBox, QTextEdit, QGroupBox, QAbstractItemView
)
from PySide6.QtCore import Qt, QSortFilterProxyModel, QRegularExpression, QDate
from PySide6.QtGui import QCursor, QColor, QFont

from app.database import get_session, close_session
from app.database.Models import Sale, SaleItem, User, Medicine, MedicineBatch


class InvoicesProxyModel(QSortFilterProxyModel):
    """Proxy model for invoice filtering."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._source_model = None
    
    def set_source_model(self, source_model):
        self._source_model = source_model
        self.setSourceModel(source_model)
        self.invalidateFilters()
    
    def filterAcceptsRow(self, source_row, source_parent):
        if not self._source_model:
            return True
        
        source_model = self._source_model.sourceModel()
        if not source_model:
            return True
        
        search_text = self.filterRegularExpression().pattern().lower()
        if not search_text:
            return True
        
        # Get all column data
        row_data = []
        for col in range(min(6, source_model.columnCount())):
            data = source_model.data(source_model.index(source_row, col), Qt.DisplayRole) or ""
            row_data.append(str(data).lower())
        
        return any(search_text in col_data for col_data in row_data)


class InvoicesTableModel:
    """Table model for invoices."""
    
    def __init__(self, session):
        self.session = session
        self.headers = ["رقم الفاتورة", "التاريخ", "اسم الكاشير", "اسم الدواء", "الكمية", "الإجمالي"]
        self._data = self._fetch_all_invoices()
    
    def _fetch_all_invoices(self):
        from app.database.Models import Sale as SaleModel
        from app.database.Models import User as UserModel
        sales = self.session.query(SaleModel).join(UserModel, SaleModel.cashier_id == UserModel.id).order_by(SaleModel.created_at.desc()).limit(50).all()
        results = []
        for s in sales:
            cashier_name = s.cashier.full_name if s.cashier else "Walk-in"
            # Get first item name for display
            first_item = "بيع multiple items" if s.items else "لا توجد عناصر"
            if s.items:
                first_item = s.items[0].medicine.name if s.items[0].medicine else "مادة不明"
            results.append({
                "invoice_number": s.id,
                "date": s.created_at.strftime("%Y-%m-%d %H:%M") if s.created_at else "",
                "cashier": cashier_name,
                "item_name": first_item,
                "item_quantity": s.items[0].quantity if s.items else 0,
                "total_amount": float(s.amount_after_discount) if s.items else 0
            })
        return results
    
    def get_row_data(self, row_index):
        if 0 <= row_index < len(self._data):
            return self._data[row_index]
        return [""] * 6
    
    def row_count(self):
        return len(self._data)
    
    def get_invoice_by_row(self, row_index):
        from app.database.Models import Sale as SaleModel
        if 0 <= row_index < len(self._data):
            return None  # Simplified
        return None


class InvoicesScreen(QWidget):
    """Invoices management screen."""
    
    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self.user = user
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Initialize the invoices UI."""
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
            QLineEdit {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
            }
            QDateEdit {
                border: 11px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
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
        
        # Search and filters row
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(15)
        
        self.search_field = QLineEdit()
        self.search_field.setPlaceholderText("بحث عن فاتورة... (رقم الفاتورة أو التاريخ)")
        self.search_field.textChanged.connect(self.filter_invoices)
        
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addDays(-30))
        
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        
        self.status_filter = QComboBox()
        self.status_filter.addItems["جميع الفواتير", "مكتملة", "مرجعة"]
        self.status_filter.currentTextChanged.connect(self.filter_by_status)
        
        filter_layout.addWidget(self.search_field, 1)
        filter_layout.addWidget(QLabel("من:"), 0)
        filter_layout.addWidget(self.date_from, 0)
        filter_layout.addWidget("الي:", 0)
        filter_layout.addWidget(self.date_to, 0)
        filter_layout.addWidget(self.status_filter, 0)
        
        main_layout.addLayout(filter_layout)
        
        # Table
        self.table_view = QTableView()
        self.table_view.setFixedHeight(400)
        self.table_view.setAlternatingRowColors(True)
        
        # Proxy model for filtering
        from app.ui.invoices.invoices_screen import InvoicesProxyModel as ProxyModel
        self.proxy = ProxyModel()
        self.table_model = InvoicesTableModel(get_session())
        self.proxy.set_source_model(self.table_model)
        self.table_view.setModel(self.proxy)
        
        self.table_view.setColumnCount(6)
        self.table_view.setHorizontalHeaderLabels(self.headers)
        
        # Set column widths
        header = self.table_view.horizontalHeader()
        header.setSectionResizeMode(0, header.ResizeToContents)  # Invoice number
        header.setSectionResizeMode(1, header.Stretch)  # Date
        header.setSectionResizeMode(2, header.Stretch)  # Cashier
        header.setSectionResizeMode(3, header.ResizeToContents)  # Item
        header.setSectionResizeMode(4, header.ResizeToContents)  # Quantity
        header.setSectionResizeMode(5, header.ResizeToContents)  # Total
        
        main_layout.addWidget(self.table_view, 1)
        
        # Buttons row
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.view_btn = QPushButton("عرض الفاتورة")
        self.print_btn = QPushButton("طباعة")
        self.export_btn = QPushButton("تصدير PDF")
        self.refresh_btn = QPushButton("تحديث")
        
        self.view_btn.clicked.connect(self.view_invoice)
        self.print_btn.clicked.connect(self.print_invoice)
        self.export_btn.clicked.connect(self.export_pdf)
        self.refresh_btn.clicked.connect(self.load_data)
        
        btn_layout.addWidget(self.view_btn)
        btn_layout.addWidget(self.print_btn)
        btn_layout.addWidget(self.export_btn)
        btn_layout.addWidget(self.refresh_btn)
        
        main_layout.addLayout(btn_layout)
    
    def filter_invoices(self):
        """Apply filtering to invoice list."""
        if self.proxy is not None:
            self.proxy.setFilterRegularExpression(self.search_field.text())
    
    def filter_by_status(self):
        """Filter by status."""
        if self.proxy is not None:
            text = self.status_filter.currentText()
            if text == "جميع الفواتير":
                self.proxy.setFilterRegularExpression("")
            else:
                self.proxy.setFilterRegularExpression(text)
    
    def load_data(self):
        """Load invoices data from database."""
        session = get_session()
        try:
            from app.database.Models import Sale as SaleModel
            
            # Refresh table model
            self.table_model = InvoicesTableModel(session)
            self.proxy.set_source_model(self.table_model)
            self.table_view.setModel(self.proxy)
            
            # Populate data
            for row in range(self.table_model.row_count()):
                data = self.table_model.get_row_data(row)
                for col, value in enumerate(data):
                    self.proxy.setData(
                        self.proxy.index(row, col),
                        value,
                        Qt.DisplayRole
                    )
            
        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء تحميل البيانات: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            close_session()
    
    def view_invoice(self):
        """View selected invoice details."""
        selected = self.table_view.selectedRows()
        if not selected:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "تنبيه", " يرجى اختيار فاتورة لعرضها")
            return
        
        row = selected[0].row()
        # Get invoice data
        model = self.table_view.model()
        inv_num = model.data(model.index(row, 0), Qt.DisplayRole) if model else None
        
        QMessageBox.information(self, "تفاصيل الفاتورة", f"تفاصيل الفاتورة رقم: {inv_num}\nسيتم عرض التفاصيل الكاملة في الإصدار القادم")
    
    def print_invoice(self):
        """Print invoice."""
        QMessageBox.information(self, "طباعة", "سيتم فتح نافذة الطباعة في الإصدار القادم")
    
    def export_pdf(self):
        """Export to PDF."""
        QMessageBox.information(self, "تصدير PDF", "سيتم تصدير الفواتير إلى PDF في الإصدار القادم")


def main():
    """Invoices main function."""
    pass