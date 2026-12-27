# Pharmacy Management System - Stage 1: Project Analysis

## 1. PROJECT OVERVIEW

### 1.1 Application Type
- Windows Desktop Application (.exe via PyInstaller)
- Arabic user interface (RTL – Right to Left)
- Fully offline operation
- Local SQLite database (migratable to PostgreSQL later)
- Multiple user accounts with role-based permissions on one computer
- Barcode scanner support
- Excel and PDF exports
- Currency: Egyptian Pound (EGP)

### 1.2 Target Audience
- Real pharmacy in Egypt
- Multiple employees sharing one computer
- Pharmacists, managers, cashiers

## 2. TECHNOLOGY STACK

### 2.1 Core Technologies
- Python 3.12+
- PySide6 for desktop GUI (Qt for Python)
- SQLite for local database
- SQLAlchemy 2.0 ORM
- Alembic for database migrations
- Pandas and OpenPyXL for Excel export
- ReportLab for PDF invoices
- PyQtGraph for charts
- Pytest for testing
- PyInstaller for Windows executable packaging

### 2.2 Development Tools
- VS Code or PyCharm editor
- Git for version control
- Windows OS

## 3. ARCHITECTURE DESIGN

### 3.1 Clean Architecture Layers

```
pharmacy_management/
├── main.py                    # Application entry point
├── requirements.txt           # Dependencies
├── README.md                  # Documentation
│
├── app/
│   ├── core/                  # Core configuration and utilities
│   │   ├── config.py          # Application configuration
│   │   ├── security.py        # Password hashing, encryption
│   │   ├── permissions.py     # Role-based permissions
│   │   └── constants.py       # Constants, currencies, units
│   │
│   ├── database/              # Database layer
│   │   ├── connection.py      # SQLAlchemy engine setup
│   │   ├── base.py            # Base model class
│   │   └── models/            # SQLAlchemy model files
│   │       ├── user.py
│   │       ├── medicine.py
│   │       ├── batch.py
│   │       └── ...
│   │
│   ├── repositories/          # Data Access Layer
│   │   ├── user_repository.py
│   │   ├── medicine_repository.py
│   │   ├── batch_repository.py
│   │   ├── purchase_repository.py
│   │   ├── sale_repository.py
│   │   └── ...
│   │
│   ├── services/              # Business Logic Layer
│   │   ├── auth_service.py    # Authentication, login, logout
│   │   ├── inventory_service.py # Stock management, batches
│   │   ├── sales_service.py   # POS, invoices, returns
│   │   ├── purchase_service.py # Purchases, suppliers
│   │   ├── returns_service.py # Medicine returns
│   │   ├── report_service.py  # Reports, analytics
│   │   └── backup_service.py  # Backup, restore
│   │
│   ├── ui/                    # Presentation Layer
│   │   ├── login/             # Login screen
│   │   ├── dashboard/         # Main dashboard
│   │   ├── inventory/         # Medicine management
│   │   ├── pos/               # Point of Sale
│   │   ├── purchases/         # Purchase module
│   │   ├── invoices/          # Invoice management
│   │   ├── suppliers/         # Supplier management
│   │   ├── users/             # User management
│   │   ├── reports/           # Reports and charts
│   │   └── settings/          # Application settings
│   │
│   ├── exports/               # Export utilities
│   │   ├── excel_exporter.py  # Excel export functionality
│   │   └── pdf_exporter.py    # PDF invoice generation
│   │
│   └── utils/                 # Helper utilities
│       ├── barcode.py         # Barcode scanning support
│       ├── validators.py      # Input validation
│       └── helpers.py         # General helpers
│
├── assets/
│   ├── icons/                 # Application icons
│   ├── fonts/                 # Arabic fonts (Cairo, Tajawal)
│   └── images/                # Pharmacy logo, images
│
├── tests/                     # Automated tests
│   ├── test_auth.py           # Authentication tests
│   ├── test_inventory.py      # Inventory tests
│   ├── test_sales.py          # Sales/POS tests
│   ├── test_purchases.py      # Purchase tests
│   ├── test_exports.py        # Export tests
│   └── test_backup.py         # Backup/restore tests
│
├── data/
│   ├── pharmacy.db            # SQLite database (created at runtime)
│   └── backups/               # Database backups
│
└── migrations/                # Alembic migration files
```

### 3.2 Data Access Layer Design (SQLite → PostgreSQL Migration)

**Key Design Principles:**
- Use SQLAlchemy 2.0 ORM with core principles
- Avoid SQLite-specific features in business logic
- Use generic SQL functions where possible
- Session management per operation

**Migration-Friendly Patterns:**
```python
# GOOD: Use SQLAlchemy expressions that work with both SQLite and PostgreSQL
from sqlalchemy import func, select, literal_column

# Bad: SQLite-specific functions
# func.date('now')  - PostgreSQL uses current_date
# func.random()     - Different syntax

# Good: Use SQLAlchemy's func with dialect-aware functions
from sqlalchemy.dialects.sqlite import functions
from sqlalchemy.dialects.postgresql import functions
```

**Session Pattern:**
- Create session per business operation
- Commit or rollback at end
- Always close session

## 4. DATABASE SCHEMA DESIGN

### 4.1 Entity-Relationship Diagram

```
USERS           ROLES           ROLE_PERMISSIONS
├── id            ├── id          ├── id
├── name          ├── name        ├── role_id
├── username      ├── description   ├── permission_id
├── password_hash             └── (role_id, permission_id) UNIQUE
├── role_id       └── is_active
├── is_active
├── created_at
├── last_login
└── FK → roles.id

MEDICINES        CATEGORIES
├── id              ├── id
├── name              ├── name
├── barcode           └── description
├── generic_name
├── category_id       └── FK → categories.id
├── manufacturer
├── base_unit
├── created_at
└── ...

MEDICINE_BATCHES
├── id
├── medicine_id       → FK → medicines.id
├── batch_number
├── purchase_price    → Decimal
├── selling_price     → Decimal
├── quantity          → Integer (base units)
├── production_date
├── expiry_date
├── supplier_id       → FK → suppliers.id (nullable)
├── created_at

SUPPLIERS
├── id
├── name
├── phone
├── address
├── email
├── notes
├── created_at

PURCHASES
├── id
├── supplier_id       → FK → suppliers.id
├── date
├── invoice_reference
├── total_amount      → Decimal
├── paid_amount       → Decimal
├── remaining_amount  → Decimal
├── created_by        → FK → users.id
├── created_at

PURCHASE_ITEMS
├── id
├── purchase_id       → FK → purchases.id
├── medicine_id       → FK → medicines.id
├── batch_number
├── quantity          → Integer
├── purchase_price    → Decimal
├── selling_price     → Decimal
├── expiry_date
├── line_total        → Decimal
└── ...

SALES
├── id
├── cashier_id        → FK → users.id (nullable for walk-in)
├── date
├── total_amount      → Decimal
├── paid_amount       → Decimal
├── remaining_amount  → Decimal
├── discount          → Decimal
├── status
├── created_at

SALE_ITEMS
├── id
├── sale_id           → FK → sales.id
├── medicine_id       → FK → medicines.id
├── batch_id          → FK → medicine_batches.id
├── quantity          → Integer (selling units)
├── unit_price        → Decimal
├── discount          → Decimal
├── line_total        → Decimal
└── ...

SALES_RETURNS
├── id
├── original_sale_id  → FK → sales.id
├── return_date
├── cashier_id        → FK → users.id
├── total_refund      → Decimal
├── status
├── created_at

RETURN_ITEMS
├── id
├── return_id         → FK → sales_returns.id
├── medicine_id       → FK → medicines.id
├── batch_id          → FK → medicine_batches.id
├── original_quantity → Integer
├── returned_quantity → Integer
├── refund_amount     → Decimal
└── ...

STOCK_MOVEMENTS
├── id
├── medicine_id       → FK → medicines.id
├── batch_id          → FK → medicine_batches.id (nullable)
├── movement_type     → Enum: PURCHASE, SALE, RETURN, ADJUSTMENT
├── quantity          → Integer
├── reference_id      → FK → purchases.id or sales.id or returns.id
├── reference_type    → String
├── date
├── notes
└── ...

CASH_SESSIONS
├── id
├── user_id           → FK → users.id
├── date
├── opening_amount    → Decimal
├── closing_amount    → Decimal
├── total_sales       → Decimal
├── total_refunds     → Decimal
├── status
├── created_at

PAYMENTS
├── id
├── cash_session_id   → FK → cash_sessions.id
├── amount            → Decimal
├── payment_method    → Enum: CASH, CARD, TRANSFER
├── date
├── notes
└── ...

SETTINGS
├── id
├── key
├── value
├── description
├── updated_at

AUDIT_LOGS
├── id
├── user_id           → FK → users.id (nullable)
├── action
├── table_name
├── record_id
├── old_value
├── new_value
├── ip_address
├── user_agent
├── date
└── ...
```

### 4.2 Key Table Design Details

#### Users Table
```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    full_name = Column(String(100), nullable=False)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)  # Argon2 hash
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    role = Relationship("Role", back_populates="users")
    audit_logs = Relationship("AuditLog", back_populates="user")
```

#### Medicine Batches (FEFO Support)
```python
class MedicineBatch(Base):
    __tablename__ = "medicine_batches"
    
    id = Column(Integer, primary_key=True)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False)
    batch_number = Column(String(50), nullable=False)
    purchase_price = Column(Numeric(14, 2), nullable=False)  # Cost per base unit
    selling_price = Column(Numeric(14, 2), nullable=False)  # Sale per base unit
    quantity = Column(Integer, nullable=False)  # In base units
    production_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)
    
    # Relationships
    medicine = Relationship("Medicine", back_populates="batches")
    supplier = Relationship("Supplier", back_populates="batches")
    sale_items = Relationship("SaleItem", back_populates="batch")
    return_items = Relationship("ReturnItem", back_populates="batch")
    stock_movements = Relationship("StockMovement", back_populates="batch")
```

#### Stock Movements
```python
class StockMovement(Base):
    __tablename__ = "stock_movements"
    
    id = Column(Integer, primary_key=True)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False)
    batch_id = Column(Integer, ForeignKey("medicine_batches.id"), nullable=True)
    movement_type = Column(String(20), nullable=False)  # PURCHASE, SALE, RETURN, ADJUSTMENT
    quantity = Column(Integer, nullable=False)  # Positive quantity, direction implied by type
    reference_id = Column(Integer, nullable=True)  # linked purchase/sale/return id
    reference_type = Column(String(50), nullable=True)  # "purchase", "sale", "return"
    date = Column(DateTime, default=func.now(), nullable=False)
    notes = Column(String(255), nullable=True)
    
    # Indexes for performance
    __table_args__ = (
        Index("ix_stock_medicine_date", "medicine_id", "date"),
        Index("ix_stock_batch_date", "batch_id", "date"),
    )
```

### 4.3 Indexes for Performance
- `users.username` - Unique index
- `medicines.barcode` - Unique index
- `medicine_batches.expiry_date` - For expiry queries
- `stock_movements.medicine_id` - For stock queries
- `stock_movements.date` - For historical queries
- `sales.date` - For sales reports
- `purchases.date` - For purchase reports

## 5. MULTIPLE USER ACCOUNTS WORKFLOW

### 5.1 Local Multi-User on One Computer
- Each user has their own account credentials
- SQLAlchemy connects to local SQLite file
- No network database sharing
- Each session is independent
- User activity is logged per-user

### 5.2 Login/Logout Flow
1. User enters username/password on login screen
2. System validates credentials against database
3. On success: load main application window, hide login
4. On failure: show error, allow retry
5. Logout: clear current user, return to login screen
6. Admin can activate/deactivate accounts

### 5.3 Permission Enforcement
- Permissions checked in Business Logic Layer
- Not just UI hiding (UI hiding is secondary)
- Each critical operation checks: `current_user.has_permission(action)`
- Admin has all permissions
- Manager has manager permissions
- Cashier has cashier permissions only

## 6. BARCODE SCANNING WORKFLOW

### 6.1 USB HID Barcode Scanner
- Scanner acts as keyboard input
- Scanned barcode sent as text input
- Need to capture the complete barcode before processing
- Typical approach: detect a termination character or use timer

### 6.2 Barcode Scanning Process
1. User scans barcode with USB scanner
2. Scanner outputs barcode number + Enter (or termination char)
3. System captures the text input
4. System searches medicine by barcode
5. If found: add to POS cart
6. If not found: show error, allow manual entry
7. If same medicine scanned again: increment quantity

### 6.3 Manual Barcode Entry
- Text field in POS for manual entry
- Same workflow as scanned barcode
- Validates against database

### 6.4 Barcode Registration
- Authorized users (Manager/Admin) can register new barcodes
- Form to add new medicine with barcode
- Barcode must be unique in system

## 7. INVENTORY & FEFO WORKFLOW

### 7.1 FEFO (First Expired, First Out)
When selling medicine:
1. Find all batches of that medicine
2. Filter out expired batches
3. Sort remaining batches by expiry date (earliest first)
4. Sell from earliest expiry batch first
5. Reduce quantity from that batch
6. If batch quantity reaches 0, mark as used

### 7.2 Stock Calculation
- Each medicine has a base unit (Box, Strip, Tablet, etc.)
- Each batch stores quantity in BASE UNITS
- All calculations convert to base unit
- Unit conversion configured per medicine

### 7.3 Unit Conversion Example
```
Medicine: Paracetamol
Base Unit: Tablet
Conversion:
1 Box = 3 Strips
1 Strip = 10 Tablets
=> 1 Box = 30 Tablets

When user sells 1 Box:
- System converts to 30 tablets
- Deducts 30 from batch quantity (in base units)
- Invoice shows "1 Box" but stores 30 in database
```

### 7.4 Stock Movement Tracking
- Every operation creates a stock_movements record
- movement_type: PURCHASE, SALE, RETURN, ADJUSTMENT
- reference links to original transaction
- Notes describe the reason

### 7.5 Low Stock/Expiry Alerts
- Configurable thresholds
- Low stock: quantity < minimum_stock setting
- Expired: expiry_date < today
- Near expiry: expiry_date within 30/60/90 days
- Shown on dashboard

## 8. PURCHASE & SALE WORKFLOW

### 8.1 Purchase Completion
1. Create purchase header
2. For each item: create purchase item + batch
3. Update batch quantities
4. Create stock_movements for PURCHASE
5. Calculate remaining amounts
6. Save entire transaction in single DB transaction

### 8.2 Sale Completion (Critical)
1. Validate all items have sufficient stock
2. Check batch expiry dates (never sell expired)
3. Apply FEFO: deduct from earliest expiry batch first
4. Create sale header
5. Create sale items
6. Deduct quantities from batches
7. Create stock_movements for SALE
8. Calculate totals, discounts, change
9. If ANY step fails: ROLLBACK entire transaction
10. Never partially complete a sale

### 8.3 Sale Returns
1. Find original sale by invoice number
2. Select items to return
3. Validate returned qty ≤ sold qty - previous returns
4. Check returned batches are not expired
5. Calculate refund amount (using original selling price or cost?)
6. Create return header + items
7. Restore eligible quantities to stock (but NOT expired)
8. Create stock_movements for RETURN
9. Keep original invoices, never delete

## 9. FINANCIAL CALCULATIONS

### 9.1 Key Definitions
- **Revenue**: Total selling price of all items sold
- **Cost of Goods Sold (COGS)**: Actual cost of batches sold (FEFO cost)
- **Gross Profit**: Revenue - COGS
- **Discounts**: Reductions applied at sale
- **Returns**: Refunded amounts
- **Net Sales**: Revenue - Discounts - Returns

### 9.2 Profit Calculation Example
```
Sold: 1 box Paracetamol
Selling Price: 50 EGP
Cost (from batch): 30 EGP
Discount: 5 EGP

Revenue: 50 EGP
COGS: 30 EGP (actual batch cost, not current purchase price)
Gross Profit: 20 EGP
Discount: 5 EGP (reduces revenue)
Net Sales: 45 EGP (revenue - discount)
```

## 10. EXPORT FUNCTIONALITY

### 10.1 Excel Exports (14 types)
- All medicines with categories
- Current inventory with quantities
- Medicine batches with details
- Low-stock medicines
- Expired medicines
- Near-expiry medicines (30/60/90 days)
- Sales invoices with details
- Sales details per invoice
- Purchases with suppliers
- Suppliers list
- Sales returns history
- Daily sales report
- Monthly sales report
- Profit/loss reports

### 10.2 PDF Exports
- Professional invoices
- Invoice with pharmacy branding
- RTL Arabic formatting
- Configurable header (name, logo, address, phone, footer)

### 10.3 Excel Requirements
- Arabic column headers
- Proper column widths
- Filters enabled
- Bold headers
- Currency formatting (EGP)
- Date formatting
- Summary sheets where appropriate
- User-selectable date range
- User chooses save location

## 11. BACKUP & RESTORE

### 11.1 Backup Strategy
- Manual backup: User-initiated, saves to chosen location
- Automatic backup: On app startup/shutdown, configurable
- Backup history: Track last 5-10 backups
- Configurable backup location
- SQLite backup API or VSS-style backup

### 11.2 Restore Process
1. Validate backup file integrity
2. Check backup is not corrupted
3. Confirm user wants to overwrite current database
4. Replace current database with backup
5. Record restore operation in audit_logs
6. Restart application

### 11.3 Backup Implementation
- Use SQLite's `.backup()` method
- Copy database file to backup location
- Include timestamp in backup filename
- Validate with PRAGMA integrity_check

## 12. POTENTIAL TECHNICAL CHALLENGES

### 12.1 Arabic RTL in PySide6
- QLayout direction property
- Qt::LayoutDirection::RightToLeft
- Font rendering with Cairo/Tajawal
- QTableWidget RTL support
- PDF RTL formatting

### 12.2 Financial Precision
- Must use Decimal, not float
- SQLite Decimal handling
- Rounding at display only, not calculation
- Avoid floating point errors in calculations

### 12.3 FEFO Complexity
- Multiple batches per medicine
- Different expiry dates
- Unit conversions
- Partial batch deductions
- Tracking remaining quantities

### 12.4 Barcode Scanning
- Timer-based capture
- Handling scanner delay
- Distinguishing from manual typing
- Special characters

### 12.5 Offline-Only Operation
- No network dependency
- All data local
- Backup must work offline
- Export files stored locally

### 12.6 PyInstaller Packaging
- Hidden imports for SQLAlchemy
- Qt platform plugins
- SQLite database path resolution
- Font embedding for Arabic

## 13. IMPLEMENTATION PLAN (STAGES)

### Stage 1: COMPLETED
- Project analysis, architecture, database schema
- Implementation plan documented

### Stage 2: Project Initialization
- Python environment setup
- requirements.txt creation
- Project directory structure
- SQLAlchemy model definitions
- Alembic configuration
- Database initialization script

### Stage 3: Authentication & Login
- User model + roles
- Password hashing (Argon2)
- Login screen (PySide6)
- Default admin creation
- Password change on first login
- Permission checks

### Stage 4: Main Window & Dashboard
- Main window with RTL layout
- Sidebar navigation (right side)
- Modern dashboard widget
- Arabic statistics cards
- Daily/Monthly charts
- Recent invoices list
- Inventory alerts

### Stage 5: Medicine & Inventory Management
- Medicine CRUD operations
- Category management
- Batch management (FEFO)
- Unit conversions
- Stock alerts (low, expired, near-expiry)
- Search/filter by name/barcode/category
- Stock movement tracking

### Stage 6: Barcode Scanning & POS
- Barcode scanner integration
- POS cart management
- Search by name/barcode
- Add/remove items from cart
- Quantity adjustment
- Discount application
- Sale completion flow
- Invoice generation
- Payment calculation

### Stage 7: Purchases & Suppliers
- Supplier CRUD
- Purchase order creation
- Purchase item management
- Stock updates on purchase
- Purchase history/search
- Supplier balance tracking

### Stage 8: Invoices & Returns
- Invoice viewing/searching
- Invoice printing/PDF export
- Sales returns module
- Return validation
- Refund calculation
- Inventory restoration on return

### Stage 9: Reports & Analytics
- Daily sales report
- Monthly sales report
- Sales by cashier
- Sales by medicine
- Purchase reports
- Inventory valuation
- Low-stock/expired/near-expiry reports
- Profit/loss reports
- Charts and graphs (PyQtGraph)

### Stage 10: Excel & PDF Exports
- 14+ Excel export types
- Professional PDF invoices
- RTL formatting in exports
- Configurable headers/footers
- User save location selection

### Stage 11: Backup & Restore
- Manual backup functionality
- Automatic backup on events
- Backup history viewer
- Restore from backup
- Integrity validation
- Corrupted backup prevention

### Stage 12: Testing & Packaging
- Pytest test suite
- Separate test database
- Critical operation tests
- Bug fixes
- PyInstaller Windows installer
- README documentation

## 14. SECURITY CONSIDERATIONS

### 14.1 Password Security
- Argon2 hashing (not bcrypt, not SHA256)
- Never store plaintext
- Force password change on first login for default admin
- Secure password storage in config

### 14.2 Permission Enforcement
- Business logic layer checks
- Not just UI visibility
- Database-level constraints where appropriate
- Audit logging of all operations

### 14.3 Data Integrity
- Transactions for critical operations
- Foreign key constraints
- SQLite WAL mode
- Busy timeout for concurrent access
- Backup before major operations

### 14.4 Input Validation
- All user inputs validated
- Barcode format validation
- Date range validation
- Quantity positive number validation
- Currency amount validation

## 15. ARABIC UI/UX CONSIDERATIONS

### 15.1 RTL Layout
- QWidget setLayoutDirection(Qt.RightToLeft)
- QLayout mirroring
- Arabic text alignment
- Sidebar on RIGHT side
- Right-aligned input fields
- Button positions mirrored from Latin layout

### 15.2 Arabic Fonts
- Cairo: Modern, readable, widely available
- Tajawal: Alternative Arabic font
- Fallback to system Arabic fonts
- Embed fonts in PyInstaller executable

### 15.3 Arabic Content
- Professional pharmacy terminology
- Proper medical/pharmaceutical Arabic terms
- Date/time in Arabic format
- Number formatting with Arabic-Indic digits optionally

### 15.4 UI Components
- Arabic dialog messages
- Arabic table headers
- Arabic column headers in exports
- Arabic footer text in invoices
- Error messages in Arabic

## 16. DATABASE MIGRATION STRATEGY

### 16.1 Alembic Setup
- Initialize alembic in project
- Create migration scripts for each change
- Versioned migrations (head tracking)
- Can revert migrations if needed

### 16.2 Migration Safety
- Never overwrite existing data
- Add columns with nullable=True initially
- Data migrations for schema changes
- Test migrations on fresh database

### 16.3 SQLite → PostgreSQL Considerations
- SQLAlchemy 2.0 dialect handling
- JSON column type differences
- Sequence handling (SERIAL vs AUTOINCREMENT)
- Date/time function differences
- Test with PostgreSQL before production deployment

## 17. SUCCESS CRITERIA

### 17.1 Functional Requirements
- [ ] Complete login/auth system with roles
- [ ] Full medicine + batch management with FEFO
- [ ] POS with barcode scanner integration
- [ ] Purchase and supplier management
- [ ] Sales returns processing
- [ ] Invoice generation with Arabic RTL
- [ ] Excel export (all 14 types)
- [ ] PDF invoice generation
- [ ] Backup and restore functionality
- [ ] Reports and analytics
- [ ] Inventory alerts (low stock, expiry)

### 17.2 Technical Requirements
- [ ] Clean architecture separation
- [ ] SQLAlchemy 2.0 ORM
- [ ] Alembic migrations
- [ ] Decimal financial calculations
- [ ] SQLite with WAL mode
- [ ] Parameterized queries
- [ ] Proper error handling
- [ ] Transaction rollback on failure
- [ ] No plaintext passwords
- [ ] Offline operation

### 17.3 Usability Requirements
- [ ] Full Arabic RTL interface
- [ ] Professional modern appearance
- [ ] Intuitive navigation
- [ ] Search and filtering everywhere
- [ ] Consistent spacing and typography
- [ ] Reusable UI components
- [ ] Configurable settings

### 17.4 Distribution Requirements
- [ ] PyInstaller Windows executable
- [ ] Single file or single directory mode
- [ ] All dependencies included
- [ ] Database created on first run
- [ ] Default admin setup
- [ ] Configurable backup location

---