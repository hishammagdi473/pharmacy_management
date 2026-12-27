"""Suppliers management screen."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QFrame,
    QLineEdit, QPushButton, QMessageBox, QHeaderView, QDialog,
    QFormLayout, QDialogButtonBox, QLabel, QComboBox, QDateEdit,
    QDoubleSpinBox, QSpinBox, QTextEdit, QAbstractItemView, QGroupBox
)
from PySide6.QtCore import Qt, QSortFilterProxyModel, QRegularExpression, QDate
from PySide6.QtGui import QCursor, QColor, QFont

from app.database import get_session, close_session
from app.database.Models import Supplier, Purchase, PurchaseItem, Medicine, Category


class SupplierProxyModel(QSortFilterProxyModel):
    """Proxy model for supplier filtering."""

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
        for col in range(source_model.columnCount()):
            data = source_model.data(source_model.index(source_row, col), Qt.DisplayRole) or ""
            row_data.append(str(data).lower())

        return any(search_text in col_data for col_data in row_data)


class SuppliersTableModel:
    """Table model for suppliers."""

    def __init__(self, session):
        self.session = session
        self.headers = ["ID", "اسم المورد", "الهاتف", "البريد الإلكتروني", "العنوان", "ملاحظات", "الحالة"]
        self._data = self._fetch_all_suppliers()

    def _fetch_all_suppliers(self):
        from app.database.Models import Supplier as SupplierModel
        suppliers = self.session.query(SupplierModel).order_by(SupplierModel.name.asc()).all()
        results = []
        for s in suppliers:
            results.append({
                "id": s.id,
                "name": s.name or "",
                "phone": s.phone or "",
                "email": s.email or "",
                "address": s.address or "",
                "notes": s.notes or "",
                "is_active": s.is_active
            })
        return results

    def get_row_data(self, row_index):
        if 0 <= row_index < len(self._data):
            s = self._data[row_index]
            return [
                str(s["id"]),
                s["name"],
                s["phone"],
                s["email"],
                s["address"],
                s["notes"],
                "Active" if s["is_active"] else "Inactive"
            ]
        return [""] * 7

    def row_count(self):
        return len(self._data)

    def get_supplier_by_row(self, row_index):
        from app.database.Models import Supplier as SupplierModel
        if 0 <= row_index < len(self._data):
            return self._data[row_index]
        return None


class SuppliersScreen(QWidget):
    """Suppliers management screen."""

    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self.user = user
        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Initialize the suppliers UI."""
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
            QComboBox {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
                min-width: 150px;
            }
            QDateEdit {
                border: 1px solid #e0e0e0;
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
        self.search_field.setPlaceholderText("Search supplier... (name or phone)")
        self.search_field.textChanged.connect(self.filter_suppliers)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["All suppliers", "Active", "Inactive"])
        self.status_filter.currentTextChanged.connect(self.filter_by_status)

        filter_layout.addWidget(self.search_field, 1)
        filter_layout.addWidget(self.status_filter, 0)

        main_layout.addLayout(filter_layout)

        # Table
        self.table_view = QTableView()
        self.table_view.setFixedHeight(400)
        self.table_view.setAlternatingRowColors(True)

        # Proxy model for filtering
        from app.ui.suppliers.suppliers_screen import SupplierProxyModel as ProxyModel
        self.proxy = ProxyModel()
        self.table_model = SuppliersTableModel(get_session())
        self.proxy.set_source_model(self.table_model)
        self.table_view.setModel(self.proxy)

        self.table_view.setColumnCount(7)
        self.table_view.setHorizontalHeaderLabels(self.headers)

        # Set column widths
        header = self.table_view.horizontalHeader()
        header.setSectionResizeMode(0, header.ResizeToContents)  # ID
        header.setSectionResizeMode(1, header.Stretch)  # Name
        header.setSectionResizeMode(2, header.ResizeToContents)  # Phone
        header.setSectionResizeMode(3, header.ResizeToContents)  # Email
        header.setSectionResizeMode(4, header.ResizeToContents)  # Address
        header.setSectionResizeMode(5, header.ResizeToContents)  # Notes
        header.setSectionResizeMode(6, header.ResizeToContents)  # Status

        main_layout.addWidget(self.table_view, 1)

        # Buttons row
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.add_btn = QPushButton("Add Supplier")
        self.edit_btn = QPushButton("Edit")
        self.delete_btn = QPushButton("Delete")
        self.refresh_btn = QPushButton("Refresh")
        self.purchase_history_btn = QPushButton("Purchase History")

        self.add_btn.clicked.connect(self.add_supplier)
        self.edit_btn.clicked.connect(self.edit_supplier)
        self.delete_btn.clicked.connect(self.delete_supplier)
        self.refresh_btn.clicked.connect(self.load_data)
        self.purchase_history_btn.clicked.connect(self.show_purchase_history)

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addWidget(self.purchase_history_btn)

        main_layout.addLayout(btn_layout)

    def filter_suppliers(self):
        """Apply filtering to supplier list."""
        if self.proxy is not None:
            self.proxy.setFilterRegularExpression(self.search_field.text())

    def filter_by_status(self):
        """Filter by status."""
        if self.proxy is not None:
            text = self.status_filter.currentText()
            if text == "All suppliers":
                self.proxy.setFilterRegularExpression("")
            else:
                self.proxy.setFilterRegularExpression(text)

    def load_data(self):
        """Load suppliers data from database."""
        session = get_session()
        try:
            from app.database.Models import Supplier as SupplierModel

            # Refresh table model
            self.table_model = SuppliersTableModel(session)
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
            QMessageBox.critical(self, "Error", f"Error loading data: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            close_session()

    def add_supplier(self):
        """Add new supplier."""
        from app.ui.suppliers.supplier_dialog import SupplierDialog
        dialog = SupplierDialog(mode="add", user=self.user, session=get_session())
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self._create_supplier(data)
            self.load_data()
        close_session()

    def edit_supplier(self):
        """Edit selected supplier."""
        selected = self.table_view.selectedRows()
        if not selected:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Warning", "Please select a supplier to edit")
            return

        row = selected[0].row()
        supplier = self._get_supplier_from_row(row)
        if not supplier:
            return

        from app.ui.suppliers.supplier_dialog import SupplierDialog
        session = get_session()
        dialog = SupplierDialog(mode="edit", supplier=supplier, user=self.user, session=session)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self._update_supplier(supplier, data)
            self.load_data()
        close_session()

    def delete_supplier(self):
        """Delete selected supplier."""
        selected = self.table_view.selectedRows()
        if not selected:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Warning", "Please select a supplier to delete")
            return

        row = selected[0].row()
        supplier = self._get_supplier_from_row(row)
        if not supplier:
            return

        reply = QMessageBox.question(
            self,
            "Confirm deletion",
            f"Do you want to delete supplier {supplier['name']}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            session = get_session()
            try:
                from app.database.Models import Supplier as SupplierModel
                sup = session.query(SupplierModel).filter(SupplierModel.id == supplier["id"]).first()
                if sup:
                    # Check if has related purchases
                    from app.database.Models import Purchase
                    has_purchases = session.query(Purchase).filter(Purchase.supplier_id == sup.id).count() > 0

                    if has_purchases:
                        QMessageBox.warning(self, "Warning", "Cannot delete supplier with previous purchase transactions")
                        close_session()
                        return

                    session.delete(sup)

                    # Audit log
                    from app.database.Models import AuditLog
                    audit = AuditLog(
                        user_id=self.user.id if self.user else 0,
                        action="supplier_delete",
                        table_name="suppliers",
                        record_id=sup.id,
                        old_value=f"name: {sup.name}",
                        new_value=None,
                    )
                    session.add(audit)
                    session.commit()
                    print(f"Supplier deleted: {sup.name}")

            except Exception as e:
                session.rollback()
                print(f"Error deleting supplier: {e}")
                import traceback
                traceback.print_exc()
            finally:
                close_session()

            self.load_data()

    def _get_supplier_from_row(self, row):
        """Get supplier object from row index."""
        table_model = self.table_view.model()
        if hasattr(table_model, 'get_supplier_by_row'):
            return table_model.get_supplier_by_row(row)
        return None

    def show_purchase_history(self):
        """Show purchase history for selected supplier."""
        selected = self.table_view.selectedRows()
        if not selected:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Warning", "Please select a supplier to view history")
            return

        row = selected[0].row()
        supplier = self._get_supplier_from_row(row)
        if not supplier:
            return

        QMessageBox.information(self, "Purchase History", f"Purchase history for {supplier['name']} will be available in the Purchases module")


def main():
    """Suppliers main function."""
    pass