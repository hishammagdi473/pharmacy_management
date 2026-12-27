# Pharmacy Management System

## Arabic Windows Desktop Application for Egyptian Pharmacies

### Overview
A complete, professional Pharmacy Management System built with Python, PySide6, and SQLAlchemy. Features Arabic RTL interface, role-based access control, inventory management with FEFO, POS, purchases, sales, returns, reports, and exports.

### Architecture
- **Clean 4-layer architecture**: Presentation → Business Logic → Data Access → Database
- **SQLAlchemy 2.0 ORM** with Alembic migrations
- **SQLite** local database (migratable to PostgreSQL)
- **Argon2** password hashing
- **PyInstaller** for Windows executable packaging

### Features (Stages Completed)

| Stage | Feature | Status |
|-------|---------|--------|
| 1 | Project analysis & architecture | ✅ Complete |
| 2 | Project initialization, environment, SQLAlchemy models, Alembic | ✅ Complete |
| 3 | Authentication, login screen, user management | ⚠ In Progress |
| 4 | Main window, Arabic RTL layout, dashboard | ⏳ Not Started |
| 5 | Medicine & inventory management | ⏳ Not Started |
| 6 | Barcode scanning & POS | ⏳ Not Started |
| 7 | Purchases & suppliers | ⏳ Not Started |
| 8 | Invoices, printing, returns | ⏳ Not Started |
| 9 | Reports & charts | ⏳ Not Started |
| 10 | Excel & PDF exports | ⏳ Not Started |
| 11 | Testing & Windows packaging | ⏳ Not Started |

### Technology Stack
- **Python 3.11+**
- **PySide6** for desktop GUI
- **SQLAlchemy 2.0** ORM
- **Alembic** for database migrations
- **SQLite** (migratable to PostgreSQL)
- **Pandas + OpenPyXL** for Excel export
- **ReportLab** for PDF invoices
- **PyQtGraph** for charts
- **Pytest** for testing
- **PyInstaller** for Windows packaging

### Installation

#### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 2. Run the Application
```bash
python main.py
```

#### 3. First-Time Setup
On first run, the application will:
- Initialize the SQLite database (`data/pharmacy.db`)
- Create the default admin account
- Display the login screen

**Default Admin Credentials:**
- **Username:** admin
- **Password:** admin123

**⚠️ IMPORTANT:** Change the default password immediately after first login!

### User Roles

| Role | Permissions |
|------|-------------|
| **Admin** | Full system access: users, settings, inventory, purchases, sales, reports, backup/restore |
| **Manager** | Inventory, purchases, sales, returns, reports, limited settings |
| **Cashier** | POS, sales invoices, view own invoices, authorized returns only |

### Database
- **Location:** `data/pharmacy.db`
- **Backup location:** `data/backups/`
- **Migration support:** Alembic configured for SQLite → PostgreSQL migration
- **WAL mode:** Enabled for better concurrency
- **Foreign keys:** Enabled

### Barcode Scanning
- Supports USB HID barcode scanners (keyboard emulation)
- Automatic capture and database lookup
- Manual entry fallback
- Authorized barcode registration

### Export Formats
- **14 Excel export types:** medicines, inventory, batches, low-stock, expired, near-expiry, sales, purchases, suppliers, returns, daily/monthly profit reports
- **PDF invoices:** Professional Arabic RTL formatting with configurable branding

### Development Status
This is an active development project. Stages 3-11 are in progress. See the STAGE_1_ANALYSIS.md for detailed architecture and implementation plan.

### License
This project is for educational and business purposes. Modify and adapt for your pharmacy needs.