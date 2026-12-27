"""Purchases management screen."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QFrame,
    QLineEdit, QPushButton, QMessageBox, QHeaderView, QDialog,
    QFormLayout, QDialogButtonBox, QLabel, QComboBox, QDateEdit,
    QDoubleSpinBox, QSpinBox, QTextEdit, QAbstractItemView, QGroupBox
)
from PySide6.QtCore import Qt, QSortFilterProxyModel, QRegularExpression, QDate, QSize
from PySide6.QtGui import QCursor, QColor, QFont

from app.database import get_session, close_session
from app.database.Models import Purchase, PurchaseItem, Supplier, Medicine, User


class PurchaseProxyModel(QSortFilterProxyModel):
    """Proxy model for purchase filtering."""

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
        for col in range(min(7, source_model.columnCount())):
            data = source_model.data(source_model.index(source_row, col), Qt.DisplayRole) or ""
            row_data.append(str(data).lower())

        return any(search_text in col_data for col_data in row_data)


class PurchasesTableModel:
    """Table model for purchases."""

    def __init__(self, session):
        self.session = session
        self.headers = ["Purchase #", "Date", "Supplier", "Total", "Paid", "Remaining", "Status"]
        self._data = self._fetch_all_purchases()

    def _fetch_all_purchases(self):
        from app.database.Models import Purchase as PurchaseModel
        from app.database.Models import Supplier
        purchases = self.session.query(PurchaseModel).join(Supplier, PurchaseModel.supplier_id == Supplier.id).order_by(PurchaseModel.created_at.desc()).all()
        results = []
        for p in purchases:
            sup_name = sup.name if sup else "-"
            results.append({
                "purchase_number": p.purchase_number or "",
                "date": p.created_at.strftime("%Y-%m-%d") if p.created_at else "",
                "supplier_name": sup_name,
                "total_amount": float(p.total_amount) if p.total_amount else 0,
                "paid_amount": float(p.paid_amount) if p.paid_amount else 0,
                "remaining_amount": float(p.remaining_amount) if p.remaining_amount else 0,
                "status": p.status or ""
            })
        return results

    def get_row_data(self, row_index):
        if 0 <= row_index < len(self._data):
            return self._data[row_index]
        return [""] * 7

    def row_count(self):
        return len(self._data)

    def get_purchase_by_row(self, row_index):
        from app.database.Models import Purchase as PurchaseModel
        if 0 <= row_index < len(self._data):
            return None  # Simplified
        return None


class PurchasesScreen(QWidget):
    """Purchases management screen."""

    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self.user = user
        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Initialize the purchases UI."""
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
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
            }
            QDoubleSpinBox {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
                min-width: 100px;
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
        self.search_field.setPlaceholderText("Search purchase... (invoice # or supplier)")
        self.search_field.textChanged.connect(self.filter_purchases)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["All statuses", "Completed", "Partial", "Cancelled"])
        self.status_filter.currentTextChanged.connect(self.filter_by_status)

        filter_layout.addWidget(self.search_field, 1)
        filter_layout.addWidget(self.status_filter, 0)

        main_layout.addLayout(filter_layout)

        # Table
        self.table_view = QTableView()
        self.table_view.setFixedHeight(400)
        self.table_view.setAlternatingRowColors(True)

        # Proxy model for filtering
        from app.ui.purchases.purchases_screen import PurchaseProxyModel as ProxyModel
        self.proxy = ProxyModel()
        self.table_model = PurchasesTableModel(get_session())
        self.proxy.set_source_model(self.table_model)
        self.table_view.setModel(self.proxy)

        self.table_view.setColumnCount(7)
        self.table_view.setHorizontalHeaderLabels(self.headers)

        # Set column widths
        header = self.table_view.horizontalHeader()
        header.setSectionResizeMode(0, header.ResizeToContents)  # Purchase number
        header.setSectionResizeMode(1, header.Stretch)  # Date
        header.setSectionResizeMode(2, header.Stretch)  # Supplier
        header.setSectionResizeMode(3, header.ResizeToContents)  # Total
        header.setSectionResizeMode(4, header.ResizeToContents)  # Paid
        header.setSectionResizeMode(5, header.ResizeToContents)  # Remaining
        header.setSectionResizeMode(6, header.ResizeToContents)  # Status

        main_layout.addWidget(self.table_view, 1)

        # Buttons row
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.add_btn = QPushButton("Add Purchase")
        self.edit_btn = QPushButton("Edit")
        self.delete_btn = QPushButton("Delete")
        self.refresh_btn = QPushButton("Refresh")

        self.add_btn.clicked.connect(self.add_purchase)
        self.edit_btn.clicked.connect(self.edit_purchase)
        self.delete_btn.clicked.connect(self.delete_purchase)
        self.refresh_btn.clicked.connect(self.load_data)

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.refresh_btn)

        main_layout.addLayout(btn_layout)

    def filter_purchases(self):
        """Apply filtering to purchase list."""
        if self.proxy is not None:
            self.proxy.setFilterRegularExpression(self.search_field.text())

    def filter_by_status(self):
        """Filter by status."""
        if self.proxy is not None:
            text = self.status_filter.currentText()
            if text == "All statuses":
                self.proxy.setFilterRegularExpression("")
            else:
                self.proxy.setFilterRegularExpression(text)

    def load_data(self):
        """Load purchases data from database."""
        session = get_session()
        try:
            from app.database.Models import Purchase as PurchaseModel

            # Refresh table model
            self.table_model = PurchasesTableModel(session)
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

    def add_purchase(self):
        """Add new purchase."""
        from app.ui.purchases.purchase_dialog import PurchaseDialog
        dialog = PurchaseDialog(mode="add", user=self.user, session=get_session())
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self._create_purchase(data)
            self.load_data()
        close_session()

    def edit_purchase(self):
        """Edit selected purchase."""
        selected = self.table_view.selectedRows()
        if not selected:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Warning", "Please select a purchase to edit")
            return

        row = selected[0].row()
        # Get purchase ID from the table
        model = self.table_view.model()
        pur_id = model.data(model.index(row, 0), Qt.DisplayRole) if model else None

        from app.ui.purchases.purchase_dialog import PurchaseDialog
        session = get_session()
        dialog = PurchaseDialog(mode="edit", purchase_id=pur_id, user=self.user, session=session)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            self._update_purchase(pur_id, data)
            self.load_data()
        close_session()

    def delete_purchase(self):
        """Delete selected purchase."""
        selected = self.table_view.selectedRows()
        if not selected:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Warning", "Please select a purchase to delete")
            return

        row = selected[0].row()
        model = self.table_view.model()
        pur_id = model.data(model.index(row, 0), Qt.DisplayRole) if model else None

        reply = QMessageBox.question(
            self,
            "Confirm deletion",
            "Delete this purchase transaction?\n\n※ Note: Cannot delete purchases with previous items",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            session = get_session()
            try:
                from app.database.Models import Purchase as PurchaseModel
                purchase = session.query(PurchaseModel).filter(PurchaseModel.id == pur_id).first()
                if purchase:
                    # Check if has related purchase items
                    from app.database.Models import PurchaseItem
                    has_items = session.query(PurchaseItem).filter(PurchaseItem.purchase_id == pur_id).count() > 0

                    if has_items:
                        QMessageBox.warning(self, "Warning", "Cannot delete purchase with previous items")
                        close_session()
                        return

                    session.delete(purchase)

                    # Audit log
                    from app.database.Models import AuditLog
                    audit = AuditLog(
                        user_id=self.user.id if self.user else 0,
                        action="purchase_delete",
                        table_name="purchases",
                        record_id=pur_id,
                        old_value=f"purchase_number: {purchase.purchase_number}",
                        new_value=None,
                    )
                    session.add(audit)
                    session.commit()
                    print(f"Purchase deleted: {pur_id}")

            except Exception as e:
                session.rollback()
                print(f"Error deleting purchase: {e}")
                import traceback
                traceback.print_exc()
            finally:
                close_session()

            self.load_data()

    def _get_purchase_from_row(self, row):
        """Get purchase object from row index."""
        table_model = self.table_view.model()
        if hasattr(table_model, 'get_purchase_by_row'):
            return table_model.get_purchase_by_row(row)
        return None


def main():
    """Purchases main function."""
    pass