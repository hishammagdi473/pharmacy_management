"""Point of Sale screen - the main sales interface."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QFrame,
    QLineEdit, QPushButton, QMessageBox, QHeaderView, QDialog,
    QFormLayout, QDialogButtonBox, QLabel, QComboBox, QSpinBox,
    QDoubleSpinBox, QGroupBox, QTableWidget, QTableWidgetItem
)
from PySide6.QtCore import Qt, QSortFilterProxyModel, QRegularExpression, QSize
from PySide6.QtGui import QCursor, QColor, QFont

from app.database import get_session, close_session
from app.database.Models import Medicine, MedicineBatch, Sale, SaleItem, User
from app.core.constants import BaseUnit, MovementType


class POSProxyModel(QSortFilterProxyModel):
    """Proxy model for POS filtering."""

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


class POSTableModel:
    """Table model for POS items."""

    def __init__(self):
        self.headers = ["اسم الدواء", "الباركود", "الكمية", "وحدة البيع", "السعر", "إجمالي"]
        self._data = []

    def add_row(self, medicine_name, barcode, quantity, unit, unit_price, total):
        self._data.append({
            "medicine_name": medicine_name,
            "barcode": barcode,
            "quantity": quantity,
            "unit": unit,
            "unit_price": unit_price,
            "total": total
        })

    def remove_row(self, index):
        if 0 <= index < len(self._data):
            self._data.pop(index)

    def get_data(self):
        return self._data

    def row_count(self):
        return len(self._data)


class POSScreen(QWidget):
    """Point of Sale screen."""

    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self.user = user
        self.cart_items = []  # List of items in the cart
        self.init_ui()
        self.load_medicines()

    def init_ui(self):
        """Initialize the POS UI."""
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
                padding: 8px;
                font-size: 13px;
                min-width: 200px;
            }
            QDoubleSpinBox {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
                min-width: 100px;
            }
            QSpinBox {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
                min-width: 80px;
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

        # ============ SEARCH SECTION ============
        search_group = QGroupBox("بحث عن دواء")
        search_group.setStyleSheet("""
            QGroupBox {
                font-size: 13px;
                font-weight: bold;
                color: #2c3e50;
                padding: 10px;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
            }
        """)

        search_layout = QHBoxLayout(search_group)
        search_layout.setSpacing(10)

        self.barcode_field = QLineEdit()
        self.barcode_field.setPlaceholderText("مسح باركود أو إدخال يدوي...")
        self.barcode_field.returnPressed.connect(self.on_barcode_scanned)

        self.search_btn = QPushButton("بحث")
        self.search_btn.clicked.connect(self.search_medicine)

        self.medicine_combo = QComboBox()
        self.medicine_combo.setMinimumWidth(300)

        search_layout.addWidget(self.barcode_field, 1)
        search_layout.addWidget(self.search_btn)
        search_layout.addWidget(self.medicine_combo, 0)

        main_layout.addWidget(search_group)

        # ============ TABLE OF AVAILABLE MEDICINES ============
        meds_group = QGroupBox("الأدوية المتاحة")
        meds_group.setStyleSheet("""
            QGroupBox {
                font-size: 13px;
                font-weight: bold;
                color: #2c3e50;
                padding: 10px;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
            }
        """)

        meds_layout = QVBoxLayout(meds_group)

        # Table of medicines
        self.medicines_table = QTableView()
        self.medicines_table.setFixedHeight(200)

        # Proxy model for filtering
        from app.ui.pos.pos_screen import POSProxyModel as ProxyModel
        self.pos_proxy = ProxyModel()
        self.pos_model = POSTableModel()
        self.pos_proxy.set_source_model(self.pos_model)
        self.medicines_table.setModel(self.pos_proxy)

        self.medicines_table.setColumnCount(5)
        self.medicines_table.setHorizontalHeaderLabels(["اسم الدواء", "الباركود", "الوحدة", "المخزون", "السعر"])

        # Set column widths
        header = self.medicines_table.horizontalHeader()
        header.setSectionResizeMode(0, header.Stretch)  # Name
        header.setSectionResizeMode(1, header.ResizeToContents)  # Barcode
        header.setSectionResizeMode(2, header.ResizeToContents)  # Unit
        header.setSectionResizeMode(3, header.ResizeToContents)  # Stock
        header.setSectionResizeMode(4, header.ResizeToContents)  # Price

        meds_layout.addWidget(self.medicines_table)

        # Action buttons for medicine selection
        action_layout = QHBoxLayout()
        self.add_to_cart_btn = QPushButton("إضافة للعربة")
        self.add_to_cart_btn.setFixedHeight(35)
        self.add_to_cart_btn.clicked.connect(self.add_to_cart)
        action_layout.addWidget(self.add_to_cart_btn)

        self.scan_another_btn = QPushButton("مسح آخر")
        self.scan_another_btn.setFixedHeight(35)
        self.scan_another_btn.clicked.connect(self.scan_another)
        action_layout.addWidget(self.scan_another_btn)

        meds_layout.addLayout(action_layout)
        main_layout.addWidget(meds_group)

        # ============ SHOPPING CART ============
        cart_group = QGroupBox("عربة التسوق")
        cart_group.setStyleSheet("""
            QGroupBox {
                font-size: 13px;
                font-weight: bold;
                color: #2c3e50;
                padding: 10px;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
            }
        """)

        cart_layout = QVBoxLayout(cart_group)

        # Cart table
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(6)
        self.cart_table.setHorizontalHeaderLabels(["اسم الدواء", "الكمية", "الوحدة", "السعر", "خصم %", "إجمالي"])
        self.cart_table.horizontalHeader().setSectionResizeMode(0, self.cart_table.horizontalHeader().Stretch)
        self.cart_table.horizontalHeader().setSectionResizeMode(1, self.cart_table.horizontalHeader().ResizeToContents)
        self.cart_table.horizontalHeader().setSectionResizeMode(2, self.cart_table.horizontalHeader().ResizeToContents)
        self.cart_table.horizontalHeader().setSectionResizeMode(3, self.cart_table.horizontalHeader().ResizeToContents)
        self.cart_table.horizontalHeader().setSectionResizeMode(4, self.cart_table.horizontalHeader().ResizeToContents)
        self.cart_table.horizontalHeader().setSectionResizeMode(5, self.cart_table.horizontalHeader().ResizeToContents)

        cart_layout.addWidget(self.cart_table)

        # Cart totals
        totals_layout = QHBoxLayout()

        self.subtotal_label = QLabel("المجموع: 0.00 ج.م")
        self.subtotal_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #2c3e50;")

        self.discount_label = QLabel("خصم: 0%")
        self.discount_label.setStyleSheet("font-size: 12px; color: #7f8c8d; margin-left: 20px;")

        self.final_total_label = QLabel("الاجمالي النهائي: 0.00 ج.م")
        self.final_total_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #27ae60; margin-left: 20px;")

        totals_layout.addWidget(self.subtotal_label)
        totals_layout.addWidget(self.discount_label, 0)
        totals_layout.addWidget(self.final_total_label, 0)

        cart_layout.addLayout(totals_layout)

        # Payment section
        payment_layout = QFormLayout()

        self.paid_amount_spin = QDoubleSpinBox()
        self.paid_amount_spin.setMaximum(1000000)
        self.paid_amount_spin.setValue(0)

        self.payment_method = QComboBox()
        from app.core.constants import PaymentMethod
        for method in PaymentMethod:
            self.payment_method.addItem(method.value, method.value)

        self.change_label = QLabel("المتبقي: 0.00 ج.م")
        self.change_label.setStyleSheet("font-size: 12px; color: #27ae60; font-weight: bold;")

        payment_layout.addRow("المبلغ المدفوع:", self.paid_amount_spin)
        payment_layout.addRow("طريقة الدفع:", self.payment_method)
        payment_layout.addRow("المتبقي:", self.change_label)

        cart_layout.addLayout(payment_layout)

        # Action buttons
        btn_layout = QHBoxLayout()
        self.apply_discount_btn = QPushButton("تطبيق خصم")
        self.apply_discount_btn.setFixedHeight(35)

        self.complete_sale_btn = QPushButton("إتمام البيع")
        self.complete_sale_btn.setFixedHeight(35)
        self.complete_sale_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
        """)
        self.complete_sale_btn.clicked.connect(self.complete_sale)

        btn_layout.addWidget(self.apply_discount_btn)
        btn_layout.addWidget(self.complete_sale_btn)

        cart_layout.addLayout(btn_layout)
        main_layout.addWidget(cart_group, 1)

        # Connect barcode field
        self.barcode_field.textChanged.connect(self.on_barcode_text_changed)

    def load_medicines(self):
        """Load medicines into the POS table."""
        session = get_session()
        try:
            from app.database.Models import Medicine as MedicineModel

            medicines = session.query(MedicineModel).filter(MedicineModel.is_active == True).all()

            pos_model = self.pos_proxy.sourceModel()
            pos_model._data = []

            for med in medicines:
                # Get total quantity across all batches
                total_qty = sum(b.quantity for b in med.batches if b.is_active)

                # Get lowest selling price from active batches
                selling_prices = [b.selling_price for b in med.batches if b.is_active]
                min_price = min(selling_prices) if selling_prices else 0

                pos_model.add_row(
                    medicine.name or "",
                    med.barcode or "",
                    total_qty,
                    med.base_unit or "Piece",
                    float(min_price) if min_price else 0,
                    float(min_price) * total_qty if total_qty else 0
                )

            self.pos_proxy.layoutChanged.emit()
            self.medicines_table.resizeColumnsToContents()

        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء تحميل الأدوية: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            close_session()

    def on_barcode_text_changed(self, text):
        """Handle barcode text changes (scanner input)."""
        # If the text is long enough and user hasn't typed recently,
        # process it as a scanned barcode
        if len(text) >= 8:  # Minimum barcode length
            # Wait a moment to see if user continues typing
            QTimer.singleShot(300, lambda: self.process_scanned_barcode(text))

    def on_barcode_scanned(self):
        """Handle barcode scan when user presses Enter."""
        text = self.barcode_field.text().strip()
        if text:
            self.process_scanned_barcode(text)

    def process_scanned_barcode(self, barcode):
        """Process a scanned barcode."""
        session = get_session()
        try:
            from app.database.Models import Medicine as MedicineModel

            # Search medicine by barcode
            medicine = session.query(MedicineModel).filter(MedicineModel.barcode == barcode).first()

            if medicine:
                # Get available batches and quantities
                active_batches = [b for b in medicine.batches if b.is_active and b.quantity > 0]

                if not active_batches:
                    from PySide6.QtWidgets import QMessageBox
                    QMessageBox.warning(self, "تنبيه", "هذا الدواء موجود ولكن المخزون закончи")
                    close_session()
                    return

                # Get the batch with earliest expiry (FEFO)
                fefo_batch = min(active_batches, key=lambda b: b.expiry_date)

                # Check if sufficient stock
                if fefo_batch.quantity <= 0:
                    from PySide6.QtWidgets import QMessageBox
                    QMessageBox.warning(self, "تنبيه", "المخزون غير كافٍ")
                    close_session()
                    return

                # Check for existing item in cart
                for item in self.cart_items:
                    if item["barcode"] == barcode:
                        # Increment quantity
                        item["quantity"] += 1
                        # Reduce batch quantity
                        for b in medicine.batches:
                            if b.batch_number == fefo_batch.batch_number:
                                b.quantity -= 1
                                break
                        self.update_cart()
                        close_session()
                        return

                # Add new item to cart
                unit_price = float(fefo_batch.selling_price)
                total = unit_price  # 1 quantity for now

                self.cart_items.append({
                    "medicine_id": medicine.id,
                    "barcode": barcode,
                    "medicine_name": medicine.name,
                    "batch_number": fefo_batch.batch_number,
                    "quantity": 1,
                    "unit": medicine.base_unit or "Piece",
                    "unit_price": unit_price,
                    "total": total,
                    "expiry_date": fefo_batch.expiry_date.isoformat() if fefo_batch.expiry_date else None
                })

                # Reduce batch quantity
                for b in medicine.batches:
                    if b.batch_number == fefo_batch.batch_number:
                        b.quantity -= 1
                        break

                self.update_cart()
                self.barcode_field.clear()
                close_session()
            else:
                from PySide6.QtWidgets import QMessageBox
                QMessageBox.warning(self, "تنبيه", "لا يوجد دواء برقم الشريط المذكور")
                self.barcode_field.clear()
                close_session()

        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "خطأ", f"حدث خطأ: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            close_session()

    def search_medicine(self):
        """Search for medicine by name."""
        text = self.barcode_field.text().strip()
        if not text:
            return

        session = get_session()
        try:
            from app.database.Models import Medicine as MedicineModel

            medicines = session.query(MedicineModel).filter(
                MedicineModel.name.contains(text) | MedicineModel.generic_name.contains(text)
            ).filter(MedicineModel.is_active == True).limit(10).all()

            # Populate combo box
            self.medicine_combo.clear()
            for med in medicines:
                display = f"{med.name} (باركود: {med.barcode})"
                self.medicine_combo.addItem(display, med.id)

            if not medicines:
                from PySide6.QtWidgets import QMessageBox
                QMessageBox.information(self, "تنبيه", "لا توجد أدوية matching البحث")

        except Exception as e:
            print(f"Search error: {e}")
        finally:
            close_session()

    def add_to_cart(self):
        """Add selected medicine to cart."""
        # Get selected row data
        selected_idx = self.medicines_table.currentIndex().row() if hasattr(self.medicines_table, 'currentIndex') else 0

        # Get data from proxy model
        model = self.medicines_table.model()
        if model:
            barcode_data = model.data(model.index(selected_idx, 1), Qt.DisplayRole) or ""
            medicine_name = model.data(model.index(selected_idx, 0), Qt.DisplayRole) or ""
            unit = model.data(model.index(selected_idx, 2), Qt.DisplayRole) or ""
            price = float(model.data(model.index(selected_idx, 4), Qt.DisplayRole) or "0")
            stock = int(model.data(model.index(selected_idx, 3), Qt.DisplayRole) or "0")

            # Add to cart with quantity 1 initially
            # Check if already in cart
            for item in self.cart_items:
                if item["barcode"] == barcode_data:
                    item["quantity"] += 1
                    # Find and reduce batch stock
                    session = get_session()
                    try:
                        from app.database.Models import Medicine as MedicineModel
                        med = session.query(MedicineModel).filter(MedicineModel.barcode == barcode_data).first()
                        if med:
                            # Find the batch and reduce
                            for b in med.batches:
                                if b.quantity > 0:
                                    b.quantity -= 1
                                    break
                    except:
                        pass
                    close_session()

                    self.update_cart()
                    return

            # Add new item
            self.cart_items.append({
                "medicine_id": None,  # Will be set if needed
                "barcode": barcode_data,
                "medicine_name": medicine_name,
                "quantity": 1,
                "unit": unit,
                "unit_price": price,
                "total": price,
                "expiry_date": None
            })

            # Reduce batch stock
            session = get_session()
            try:
                from app.database.Models import Medicine as MedicineModel
                med = session.query(MedicineModel).filter(MedicineModel.barcode == barcode_data).first()
                if med and med.batches:
                    # Reduce from first available batch
                    for b in med.batches:
                        if b.quantity > 0:
                            b.quantity -= 1
                            break
            except:
                pass
            close_session()

            self.update_cart()

    def update_cart(self):
        """Update the cart table and totals."""
        self.cart_table.setRowCount(0)

        subtotal = 0

        for row_idx, item in enumerate(self.cart_items):
            self.cart_table.insertRow(row_idx)

            # Medicine name
            name_item = QTableWidgetItem(item["medicine_name"])
            name_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.cart_table.setItem(row_idx, 0, name_item)

            # Quantity
            qty_item = QTableWidgetItem(str(item["quantity"]))
            qty_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.cart_table.setItem(row_idx, 1, qty_item)

            # Unit
            unit_item = QTableWidgetItem(item["unit"])
            unit_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.cart_table.setItem(row_idx, 2, unit_item)

            # Price
            price_item = QTableWidgetItem(f"{item['unit_price']:.2f}")
            price_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.cart_table.setItem(row_idx, 3, price_item)

            # Discount %
            discount_item = QTableWidgetItem("0")
            discount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.cart_table.setItem(row_idx, 4, discount_item)

            # Total
            total = item["unit_price"] * item["quantity"]
            total_item = QTableWidgetItem(f"{total:.2f}")
            total_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.cart_table.setItem(row_idx, 5, total_item)

            subtotal += total

        # Update totals
        self.subtotal_label.setText(f"المجموع: {subtotal:.2f} ج.م")

        # Calculate change
        # For now, just show subtotal - full POS would need payment processing
        self.final_total_label.setText(f"الاجمالي النهائي: {subtotal:.2f} ج.م")

        # Enable complete sale if cart has items
        if self.cart_items:
            self.complete_sale_btn.setEnabled(True)
        else:
            self.complete_sale_btn.setEnabled(False)

    def complete_sale(self):
        """Complete the sale transaction."""
        if not self.cart_items:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "تنبيه", "العربة فارغة")
            return

        # Validate each item
        session = get_session()
        try:
            from app.database.Models import Medicine as MedicineModel, Sale, SaleItem
            from datetime import datetime

            # Create sale header
            sale = Sale(
                cashier_id=self.user.id if self.user else 0,
                discount=0,
                discount_percent=0,
                total_amount=0,  # Will calculate
                amount_after_discount=0,
                paid_amount=0,
                remaining_amount=0,
                status="Completed",
                notes=""
            )

            session.add(sale)
            session.flush()  # Get sale ID

            # Calculate totals and create sale items
            total_amount = 0

            for cart_item in self.cart_items:
                # Find the medicine and batch
                med = session.query(MedicineModel).filter(
                    MedicineModel.barcode == cart_item["barcode"]
                ).first() if cart_item["barcode"] else None

                if not med:
                    from PySide6.QtWidgets import QMessageBox
                    QMessageBox.warning(self, "خطأ", f"الدواء {cart_item['medicine_name']} غير موجود في قاعدة البيانات")
                    session.rollback()
                    close_session()
                    return

                # Find the specific batch (FEFO - first expired, first out)
                active_batches = [b for b in med.batches if b.is_active and b.quantity > 0]
                if not active_batches:
                    from PySide6.QtWidgets import QMessageBox
                    QMessageBox.warning(self, "خطأ", f"لا توجد دفعات متوفرة للدواء {med.name}")
                    session.rollback()
                    close_session()
                    return

                # Sort by expiry date (FEFO)
                fefo_batch = min(active_batches, key=lambda b: b.expiry_date)

                # Validate quantity available
                if fefo_batch.quantity < cart_item["quantity"]:
                    from PySide6.QtWidgets import QMessageBox
                    QMessageBox.warning(self, "خطأ", f"المخزون غير كافٍ للدواء {med.name}. المتوفر: {fefo_batch.quantity}")
                    session.rollback()
                    close_session()
                    return

                # Calculate line totals
                unit_price = float(fefo_batch.selling_price)
                line_total = unit_price * cart_item["quantity"]
                discount = 0  # Will be calculated from UI
                line_discount = min(discount, line_total * 0.2)  # Max 20% discount

                # Create sale item
                sale_item = SaleItem(
                    sale_id=sale.id,
                    medicine_id=med.id,
                    batch_id=fefo_batch.id,
                    quantity=cart_item["quantity"],
                    unit_price=unit_price,
                    discount=discount,
                    line_total=line_total - line_discount
                )

                session.add(sale_item)

                # Deduct from batch using FEFO
                fefo_batch.quantity -= cart_item["quantity"]

                # Create stock movement
                from app.database.Models import StockMovement
                stock_movement = StockMovement(
                    medicine_id=med.id,
                    batch_id=fefo_batch.id,
                    movement_type=MovementType.SALE,
                    quantity=cart_item["quantity"],
                    reference_id=sale.id,
                    reference_type="sale",
                    notes=f"Sale by cashier {self.user.username if self.user else 'unknown'}"
                )
                session.add(stock_movement)

                total_amount += line_total - line_discount

            # Update sale totals
            sale.total_amount = total_amount
            # Apply any discount from UI
            discount_percent = 0  # Would come from discount input
            discount_amount = total_amount * (discount_percent / 100) if discount_percent else 0
            sale.discount = discount_amount
            sale.discount_percent = discount_percent
            sale.amount_after_discount = total_amount - discount_amount

            # Set payment info - simplified, assume cash
            sale.paid_amount = subtotal  # Would be from payment
            sale.remaining_amount = 0  # Change

            session.commit()

            # Audit log
            from app.database.Models import AuditLog
            audit = AuditLog(
                user_id=self.user.id if self.user else 0,
                action="sale_create",
                table_name="sales",
                record_id=sale.id,
                old_value=None,
                new_value=f"Sale completed: {total_amount:.2f} EGP"
            )
            session.add(audit)
            session.commit()

            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self, "نجاح", f"تم إتمام البيع successfully\nإجمالي: {total_amount:.2f} ج.م")

            # Clear cart and refresh
            self.cart_items = []
            self.update_cart()
            self.load_medicines()
            self.barcode_field.clear()

            # Show success and reset payment form
            self.paid_amount_spin.setValue(0)
            self.change_label.setText("المتبقي: 0.00 ج.م")

        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "خطأ", f"فشل إتمام البيع: {str(e)}")
            import traceback
            traceback.print_exc()
            try:
                session.rollback()
            except:
                pass
        finally:
            close_session()

    def scan_another(self):
        """Prepare for another barcode scan."""
        self.barcode_field.clear()
        self.barcode_field.setFocus()


def main():
    """POS main function."""
    pass