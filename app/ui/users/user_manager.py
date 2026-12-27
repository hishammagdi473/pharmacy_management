"""User management module for admin operations."""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView,
    QLineEdit, QPushButton, QMessageBox, QHeaderView,
)
from PySide6.QtCore import Qt, QSortFilterProxyModel, QRegularExpression
from PySide6.QtGui import QCursor, QColor, QBrush

from app.database import get_session, close_session
from app.database.Models import User, Role, role_permission
from app.core.security import verify_password, hash_password
from app.core.config import BASE_DIR