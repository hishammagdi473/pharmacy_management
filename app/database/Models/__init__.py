"""Initialize the models package and export all models."""

# Export all models so they can be imported and registered with SQLAlchemy
from app.database.Models.role import Role, role_permission
from app.database.Models.User import User
from app.database.Models.category import Category
from app.database.Models.medicine import Medicine
from app.database.Models.medicine_batches import MedicineBatch
from app.database.Models.supplier import Supplier
from app.database.Models.purchase import Purchase
from app.database.Models.purchase_item import PurchaseItem
from app.database.Models.sale import Sale
from app.database.Models.sale_item import SaleItem
from app.database.Models.sales_return import SalesReturn
from app.database.Models.return_item import ReturnItem
from app.database.Models.stock_movement import StockMovement
from app.database.Models.cash_session import CashSession
from app.database.Models.payment import Payment
from app.database.Models.setting import Setting
from app.database.Models.audit_log import AuditLog

# Export for convenience
__all__ = [
    "Role",
    "User", 
    "Category",
    "Medicine",
    "MedicineBatch",
    "Supplier",
    "Purchase",
    "PurchaseItem",
    "Sale",
    "SaleItem",
    "SalesReturn",
    "ReturnItem",
    "StockMovement",
    "CashSession",
    "Payment",
    "Setting",
    "AuditLog",
    "role_permission",
]