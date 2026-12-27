"""Constants and enumerations for the Pharmacy Management System."""

# Role definitions
class Role:
    ADMIN = "admin"
    MANAGER = "manager"
    CASHIER = "cashier"


# Movement type enumeration
class MovementType:
    PURCHASE = "Purchase"
    SALE = "Sale"
    RETURN = "Return"
    ADJUSTMENT = "Adjustment"
    EXPIRY_REMOVE = "ExpiryRemove"


# Sale status enumeration
class SaleStatus:
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"
    REFUNDED = "Refunded"


# Payment method enumeration
class PaymentMethod:
    CASH = "Cash"
    CARD = "Card"
    TRANSFER = "Transfer"
    CHECK = "Check"


# Discount type enumeration
class DiscountType:
    PERCENTAGE = "Percentage"
    AMOUNT = "Amount"


# Medicine base units
class BaseUnit:
    BOX = "Box"
    STRIP = "Strip"
    TABLET = "Tablet"
    BOTTLE = "Bottle"
    PIECE = "Piece"


# Expiry alert thresholds (in days)
class ExpiryAlertThreshold:
    LOW_STOCK = 0  # Configurable
    EXPIRY_30_DAYS = 30
    EXPIRY_60_DAYS = 60
    EXPIRY_90_DAYS = 90


# Transaction types for financial reporting
class TransactionType:
    REVENUE = "Revenue"
    COGS = "Cost of Goods Sold"
    DISCOUNT = "Discount"
    RETURN = "Return"
    NET_SALES = "Net Sales"


# Arabic month names (for display)
ARABIC_MONTHS = {
    1: "يناير",
    2: "فبراير",
    3: "مارس",
    4: "أبريل",
    5: "مايو",
    6: "يونيو",
    7: "يوليو",
    8: "أغسطس",
    9: "سبتمبر",
    10: "أكتوبر",
    11: "نوفمبر",
    12: "ديسمبر",
}

# Arabic day names (for display)
ARABIC_DAYS = {
    0: "الأحد",
    1: "الاثنين",
    2: "الثلاثاء",
    3: "الأربعاء",
    4: "الخميس",
    5: "الجمعة",
    6: "السبت",
}

# Direction settings
LAYOUT_DIRECTION = "RTL"  # Right To Left
QT_LAYOUT_DIR = "RightToLeft"  # PySide6 constant name

# Database table names (for raw SQL queries if needed)
TABLE_USERS = "users"
TABLE_ROLES = "roles"
TABLE_PERMISSIONS = "permissions"
TABLE_ROLE_PERMISSIONS = "role_permissions"
TABLE_MEDICINES = "medicines"
TABLE_CATEGORIES = "categories"
TABLE_MEDICINE_BATCHES = "medicine_batches"
TABLE_SUPPLIERS = "suppliers"
TABLE_PURCHASES = "purchases"
TABLE_PURCHASE_ITEMS = "purchase_items"
TABLE_SALES = "sales"
TABLE_SALE_ITEMS = "sale_items"
TABLE_SALES_RETURNS = "sales_returns"
TABLE_RETURN_ITEMS = "return_items"
TABLE_STOCK_MOVEMENTS = "stock_movements"
TABLE_CASH_SESSIONS = "cash_sessions"
TABLE_PAYMENTS = "payments"
TABLE_SETTINGS = "settings"
TABLE_AUDIT_LOGS = "audit_logs"


# Index names for database optimization
INDEX_USERS_USERNAME = "ix_users_username"
INDEX_MEDICINES_BARCODE = "ix_medicines_barcode"
INDEX_MEDICINE_BATCHES_EXPIRY = "ix_medicine_batches_expiry_date"
INDEX_STOCK_MOVEMENTS_MEDICINE = "ix_stock_movements_medicine_id"
INDEX_STOCK_MOVEMENTS_DATE = "ix_stock_movements_date"
INDEX_SALES_DATE = "ix_sales_date"
INDEX_PURCHASES_DATE = "ix_purchases_date"


# Error messages (in Arabic)
ERROR_MESSAGES = {
    "invalid_login": "اسم المستخدم أو كلمة المرور غير صحيحة",
    "password_too_short": "كلمة المرور يجب أن تكون almeno 6 أحرف",
    "password_mismatch": "كلا الحالتين من كلمات المرور غير متطابقة",
    "insufficient_stock": "المخزون غير كافٍ",
    "expired_medicine": "لا يمكن بيع دواء منتهي الصلاحية",
    "negative_stock": "لا يمكن أن يكون المخزون سالباً",
    "barcode_exists": "كود الشريط موجود بالفعل",
    "barcode_not_found": "لا توجد دواء برقم الشريط المذكور",
    "unauthorized_action": "لا تملك صلاحية performing this action",
    "invalid_discount": "نسبة الخصم تتجاوز الحد المسموح",
    "sale_cancelled": "تم إلغاء البيع",
    "backup_failed": "فشل في إنشاء نسخة احتياطية",
    "restore_failed": "فشل في استعادة النسخة الاحتياطية",
}


# Success messages (in Arabic)
SUCCESS_MESSAGES = {
    "login_success": "تم تسجيل الدخول بنجاح",
    "logout_success": "تم تسجيل الخروج بنجاح",
    "medicine_created": "تم إضافة الدواء بنجاح",
    "medicine_updated": "تم تحديث بيانات الدواء بنجاح",
    "password_changed": "تم تغيير كلمة المرور بنجاح",
    "backup_created": "تم إنشاء نسخة احتياطية بنجاح",
    "restore_successful": "تم الاستعادة من النسخة الاحتياطية بنجاح",
}