"""Medicine inventory management screen."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QFrame,
    QLineEdit, QPushButton, QMessageBox, QHeaderView, QDialog,
    QFormLayout, QDialogButtonBox, QLabel, QComboBox, QCheckBox,
    QDoubleSpinBox, QSpinBox, QMessageBox
)
from PySide6.QtCore import Qt, QSortFilterProxyModel, QRegularExpression, QStringListModel
from PySide6.QtGui import QCursor, QColor, QIcon, QFont

from app.database import get_session, close_session
from app.database.Models import Medicine, Category, Role
from app.core.security import hash_password
from app.core.config import BASE_DIR


class MedicineModel(QSortFilterProxyModel):
    """Model for medicine data with filtering."""
    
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
        
        # Get row data
        row_data = []
        for col in range(source_model.columnCount()):
            data = source_model.data(source_model.index(source_row, col), Qt.DisplayRole) or ""
            row_data.append(str(data).lower())
        
        return any(search_text in col_data for col_data in row_data)


class InventoryTableModel:
    """Table model for medicine inventory."""
    
    def __init__(self, session):
        self.session = session
        self.headers = ["ID", "اسم الدواء", "اسم تجاري", "الباركود", "الفئة", "الوحدة الأساسية", "الكمية", "الحد الأدنى", "الحالة"]
        self._data = self._fetch_all_medicines()
    
    def _fetch_all_medicines(self):
        from app.database.Models import Medicine as MedicineModel
        from app.database.Models import Category
        medicines = self.session.query(MedicineModel).join(Category, MedicineModel.category_id == Category.id).outerjoin().all()
        results = []
        for m in medicines:
            cat_name = m[1].name if m[1] else "لا يوجد"
            results.append({
                "id": m[0].id,
                "name": m[0].name or "",
                "generic": m[0].generic_name or "",
                "barcode": m[0].barcode or "",
                "category": cat_name,
                "unit": m[0].base_unit or "-",
                "quantity": sum(b.quantity for b in m[0].batches if b.is_active) if hasattr(m[0], 'batches') else 0,
                "min_stock": m[0].minimum_stock or 0,
                "is_active": m[0].is_active
            })
        return results
    
    def row_count(self):
        return len(self._data)
    
    def get_row_data(self, row_index):
        if 0 <= row_index < len(self._data):
            return self._data[row_index]
        return [""] * 9
    
    def get_medicine_by_row(self, row_index):
        from app.database.Models import Medicine as MedicineModel
        # This is simplified - in real app would map back
        return None


class InventoryScreen(QWidget):
    """Medicine inventory management screen."""
    
    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self.user = user
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Initialize the inventory UI."""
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
            QLineEdit {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
            }
            QComboBox {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
                min-width: 150px;
            }
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Search and filters row
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(15)
        
        self.search_field = QLineEdit()
        self.search_field.setPlaceholderText("بحث عن دواء (اسم أو باركود)")
        self.search_field.textChanged.connect(self.filter_medicines)
        
        self.category_filter = QComboBox()
        self.category_filter.setPlaceholderText("فئة الدواء")
        # Will populate later
        
        self.unit_filter = QComboBox()
        self.unit_filter.setPlaceholderText("وحدة القياس")
        
        self.status_filter = QComboBox()
        self.status_filter.addItems["全部", "نشط", "غير نشط"]
        
        filter_layout.addWidget(self.search_field, 1)
        filter_layout.addWidget(self.category_filter, 0)
        filter_layout.addWidget(self.unit_filter, 0)
        filter_layout.addWidget(self.status_filter, 0)
        
        main_layout.addLayout(filter_layout)
        
        # Table
        self.table_view = QTableView()
        self.table_view.setFixedHeight(400)
        self.table_view.setAlternatingRowColors(True)
        
        # Setup proxy model for filtering
        from app.ui.inventory.inventory_screen import MedicineModel as ProxyModel
        self.proxy = ProxyModel()
        self.table_model = InventoryTableModel(get_session())
        self.proxy.set_source_model(self.table_model)
        self.table_view.setModel(self.proxy)
        
        self.table_view.setColumnCount(9)
        self.table_view.setHorizontalHeaderLabels(self.headers)
        
        # Set column widths
        header = self.table_view.horizontalHeader()
        header.setSectionResizeMode(0, header.ResizeToContents)  # ID
        header.setSectionResizeMode(1, header.Stretch)  # Name
        header.setSectionResizeMode(2, header.ResizeToContents)  # Generic
        header.setSectionResizeMode(3, header.ResizeToContents)  # Barcode
        header.setSectionResizeMode(4, header.ResizeToContents)  # Category
        header.setSectionResizeMode(5, header.ResizeToContents)  # Unit
        header.setSectionResizeMode(6, header.ResizeToContents)  # Quantity
        header.setSectionResizeMode(7, header.ResizeToContents)  # Min stock
        header.setSectionResizeMode(8, header.ResizeToContents)  # Status
        
        main_layout.addWidget(self.table_view, 1)
        
        # Buttons row
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.add_btn = QPushButton("إضافة دواء")
        self.edit_btn = QPushButton("تعديل")
        self.delete_btn = QPushButton("حذف")
        self.refresh_btn = QPushButton("تحديث")
        self.add_barcode_btn = QPushButton("إضافة باركود")
        
        self.add_btn.clicked.connect(self.add_medicine)
        self.edit_btn.clicked.connect(self.edit_medicine)
        self.delete_btn.clicked.connect(self.delete_medicine)
        self.refresh_btn.clicked.connect(self.load_data)
        self.add_barcode_btn.clicked.connect(self.add_barcode)
        
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addWidget(self.add_barcode_btn)
        
        main_layout.addLayout(btn_layout)
    
    def filter_medicines(self):
        """Apply filtering to medicine list."""
        if self.proxy is not None:
            self.proxy.setFilterRegularExpression(self.search_field.text())
    
    def load_data(self):
        """Load medicine data from database."""
        session = get_session()
        try:
            from app.database.Models import Medicine as MedicineModel, Category
            
            # Refresh table model
            self.table_model = InventoryTableModel(session)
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
            
            # Update category filter
            self.category_filter.clear()
            self.category_filter.addItem("جميع الفئات")
            categories = session.query(Category).distinct().all()
            for cat in categories:
                self.category_filter.addItem(cat.name or "فئة غير معروفة")
            
        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء تحميل البيانات: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            close_session()
    
    def add_medicine(self):
        """Add new medicine dialog."""
        from app.ui.inventory.inventory_dialog import MedicineDialog
        dialog = MedicineDialog(mode="add", user=self.user, session=get_session())
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self._create_medicine(data)
            self.load_data()
    
    def edit_medicine(self):
        """Edit selected medicine."""
        selected = self.table_view.selectedRows()
        if not selected:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "تنبيه", " يرجى اختيار دواء لتعديل")
            return
        
        row = selected[0].row()
        # Get medicine ID from the table
        model = self.table_view.model()
        med_id = model.data(model.index(row, 0), Qt.DisplayRole) if model else None
        
        from app.ui.inventory.inventory_dialog import MedicineDialog
        session = get_session()
        dialog = MedicineDialog(mode="edit", medicine_id=med_id, user=self.user, session=session)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self._update_medicine(med_id, data)
            self.load_data()
        close_session()
    
    def delete_medicine(self):
        """Delete selected medicine."""
        selected = self.table_view.selectedRows()
        if not selected:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "تنبيه", " يرجى اختيار دواء للحذف")
            return
        
        row = selected[0].row()
        model = self.table_view.model()
        med_id = model.data(model.index(row, 0), Qt.DisplayRole) if model else None
        
        reply = QMessageBox.question(
            self,
            "تأكيد الحذف",
            "هل تريد حذف هذا الدواء؟\n\n※ ملاحظة: لا يمكن حذف أدوية لها معاملات تاريخية",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            session = get_session()
            from app.database.Models import Medicine as MedicineModel
            medicine = session.query(MedicineModel).filter(MedicineModel.id == med_id).first()
            if medicine:
                # Check if has related transactions
                from app.database.Models import SaleItem, PurchaseItem
                has_sales = session.query(SaleItem).filter(SaleItem.medicine_id == med_id).count() > 0
                has_purchases = session.query(PurchaseItem).filter(PurchaseItem.medicine_id == med_id).count() > 0
                
                if has_sales or has_purchases:
                    QMessageBox.warning(self, "تنبيه", "لا يمكن حذف دواء له معاملات شراء أو بيع سابقة")
                    close_session()
                    return
                
                session.delete(medicine)
                
                # Audit log
                from app.database.Models import AuditLog
                audit = AuditLog(
                    user_id=self.user.id if self.user else 0,
                    action="medicine_delete",
                    table_name="medicines",
                    record_id=med_id,
                    old_value=f"name: {medicine.name}",
                    new_value=None,
                )
                session.add(audit)
                session.commit()
                print(f"Medicine deleted: {medicine.name}")
            
            close_session()
            self.load_data()
    
    def add_barcode(self):
        """Add barcode for medicine."""
        from PySide6.QtWidgets import QInputDialog, QMessageBox
        barcode, ok = QInputDialog.getText(self, "إضافة باركود", "ادخل كود الشريط:")
        if ok and barcode:
            session = get_session()
            try:
                from app.database.Models import Medicine as MedicineModel
                medicine = session.query(MedicineModel).filter(MedicineModel.barcode == barcode).first()
                if medicine:
                    QMessageBox.warning(self, "تنبيه", "كود الشريط موجود بالفعل")
                else:
                    # This would need medicine selection - simplified
                    QMessageBox.information(self, "تنبيه", "يجب تحديد الدواء أولاً من القائمة")
            except Exception as e:
                print(f"Error adding barcode: {e}")
            finally:
                close_session()


def main():
    """Inventory main function."""
    pass