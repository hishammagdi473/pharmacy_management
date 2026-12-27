"""Reports and analytics screen."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QFrame,
    QLineEdit, QPushButton, QMessageBox, QHeaderView, QDialog,
    QFormLayout, QDialogButtonBox, QLabel, QComboBox, QDateEdit,
    QDoubleSpinBox, QSpinBox, QGroupBox, QTabWidget, QTableWidget,
    QTableWidgetItem
)
from PySide6.QtCore import Qt, QSortFilterProxyModel, QRegularExpression, QDate, QSize
from PySide6.QtGui import QCursor, QColor, QFont

from app.database import get_session, close_session
from app.database.Models import Sale, SaleItem, Purchase, PurchaseItem, Medicine, User
from datetime import datetime, timedelta


class ReportsScreen(QWidget):
    """Reports and analytics screen."""

    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self.user = user
        self.init_ui()
        self.load_data()

    def init_ui(self):
        """Initialize the reports UI."""
        self.setStyleSheet("""
            QWidget {
                font-family: 'Cairo', 'Tajawal', sans-serif;
                background-color: #f0f2f5;
            }
            QTableView, QTableWidget {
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

        # Reports tab widget
        self.tabs = QTabWidget()

        # ============ Daily Sales Report Tab ============
        daily_tab = QWidget()
        daily_layout = QVBoxLayout(daily_tab)

        # Date range
        date_layout = QHBoxLayout()
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addDays(-7))
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())

        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.search_reports)

        date_layout.addWidget(QLabel("From:"))
        date_layout.addWidget(self.date_from)
        date_layout.addWidget(QLabel("To:"))
        date_layout.addWidget(self.date_to)
        date_layout.addWidget(search_btn)

        daily_layout.addLayout(date_layout)

        # Sales summary
        self.daily_summary = QLabel("No data")
        daily_layout.addWidget(self.daily_summary)

        # Sales table
        self.daily_table = QTableView()
        self.daily_table.setFixedHeight(200)
        daily_layout.addWidget(self.daily_table)

        self.tabs.addTab(daily_tab, "Daily Sales")

        # ============ Monthly Sales Report Tab ============
        monthly_tab = QWidget()
        monthly_layout = QVBoxLayout(monthly_tab)
        monthly_layout.addWidget(QLabel("Monthly sales report"))
        self.tabs.addTab(monthly_tab, "Monthly Sales")

        # ============ Sales by Cashier Tab ============
        cashier_tab = QWidget()
        cashier_layout = QVBoxLayout(cashier_tab)
        cashier_layout.addWidget(QLabel("Sales by cashier"))
        self.tabs.addTab(cashier_tab, "Sales by Cashier")

        # ============ Sales by Medicine Tab ============
        medicine_tab = QWidget()
        medicine_layout = QVBoxLayout(medicine_tab)
        medicine_layout.addWidget(QLabel("Sales by medicine"))
        self.tabs.addTab(medicine_tab, "Sales by Medicine")

        # Add tabs to main layout
        main_layout.addWidget(self.tabs, 1)

        # Action buttons
        btn_layout = QHBoxLayout()
        export_btn = QPushButton("Export report")
        export_btn.clicked.connect(self.export_report)
        btn_layout.addWidget(export_btn)
        main_layout.addLayout(btn_layout)

    def search_reports(self):
        """Search reports based on criteria."""
        pass

    def load_data(self):
        """Load reports data from database."""
        session = get_session()
        try:
            from app.database.Models import Sale as SaleModel

            # Daily sales summary
            date_from = self.date_from.date().toPython()
            date_to = self.date_to.date().toPython()

            sales = session.query(SaleModel).filter(
                SaleModel.created_at >= date_from,
                SaleModel.created_at <= date_to,
                SaleModel.status == "Completed"
            ).all()

            total_sales = sum(float(s.amount_after_discount) for s in sales)
            invoice_count = len(sales)

            self.daily_summary.setText(
                f"Total sales: {total_sales:.2f} EGP\nInvoice count: {invoice_count}"
            )

            # Populate daily table - simplified
            # Would need proper model setup

        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Error", f"Error loading data: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            close_session()

    def export_report(self):
        """Export report."""
        QMessageBox.information(self, "Export report", "Exporting report in upcoming version")


def main():
    """Reports main function."""
    pass