import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).parent.parent.parent  # C:\Users\Hisham\Documents\Default Project\pharmacy_management
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "pharmacy.db"
BACKUP_DIR = DATA_DIR / "backups"

# Database settings
SQLITE_URL = f"sqlite:///{DB_PATH}"
SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", SQLITE_URL)

# Enable WAL mode and busy timeout for SQLite
SQLALCHEMY_ENGINE_KWARGS = {
    "poolclass": "null",
    "connect_args": {
        "check_same_thread": False,
        "timeout": 30,  # busy timeout in seconds
    },
}

# Application settings
APP_NAME = "Pharmacy Management System"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "نظام إدارة صيدلية عربي"
PYTHON_HOST_NAME = "localhost"
PYTHON_PORT = 5000

# UI settings
WINDOW_TITLE = "نظام إدارة الصيدلية"
PRIMARY_FONT = "Cairo"
PRIMARY_FONT_SIZE = 12
WINDOW_MIN_WIDTH = 1024
WINDOW_MIN_HEIGHT = 768

# Currency settings
CURRENCY_SYMBOL = "ج.م"  # Egyptian Pound
CURRENCY_NAME = "EGP"
DECIMAL_PLACES = 2

# Unit settings
BASE_UNITS = ["Box", "Strip", "Tablet", "Bottle", "Piece"]

# Barcode settings
BARCODE_PREFIX = "PHM"
BARCODE_LENGTH = 12

# Backup settings
BACKUP_INTERVAL_HOURS = 24
MAX_BACKUP_COUNT = 10
DEFAULT_BACKUP_LOCATION = str(BACKUP_DIR)

# Role permissions
class Permissions:
    # Admin permissions
    ADMIN_ALL = "all"
    USER_MANAGE = "users_manage"
    SETTINGS_MANAGE = "settings_manage"
    INVENTORY_VIEW = "inventory_view"
    INVENTORY_EDIT = "inventory_edit"
    PURCHASE_VIEW = "purchase_view"
    PURCHASE_EDIT = "purchase_edit"
    SALES_VIEW = "sales_view"
    SALES_EDIT = "sales_edit"
    REPORTS_VIEW = "reports_view"
    BACKUP_RESTORE = "backup_restore"
    
    # Manager permissions
    MANAGER_BASE = "manager_base"
    INVENTORY_MANAGE = "inventory_manage"
    PURCHASE_MANAGE = "purchase_manage"
    SALES_MANAGE = "sales_manage"
    RETURNS_MANAGE = "returns_manage"
    REPORTS_MANAGE = "reports_manage"
    
    # Cashier permissions
    CASHIER_BASE = "cashier_base"
    POS_OPERATE = "pos_operate"
    SALES_VIEW_OWN = "sales_view_own"
    RETURNS_AUTHORIZED = "returns_authorized"

# Invoice settings
class InvoiceSettings:
    INVOICE_PREFIX = "INV"
    INVOICE_NUMBER_LENGTH = 6
    DEFAULT_DISCOUNT_LIMIT = 20  # maximum discount percentage
    PRINT_QUALITY = "high"

# Settings keys
class SettingsKeys:
    PHARMACY_NAME = "pharmacy_name"
    PHARMACY_ADDRESS = "pharmacy_address"
    PHARMACY_PHONE = "pharmacy_phone"
    PHARMACY_LOGO = "pharmacy_logo"
    INVOICE_FOOTER = "invoice_footer"
    LOW_STOCK_THRESHOLD = "low_stock_threshold"
    EXPIRY_ALERT_DAYS_30 = "expiry_alert_30_days"
    EXPIRY_ALERT_DAYS_60 = "expiry_alert_60_days"
    EXPIRY_ALERT_DAYS_90 = "expiry_alert_90_days"