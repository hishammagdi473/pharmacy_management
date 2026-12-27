"""Database connection and SQLAlchemy engine configuration."""

import warnings
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.pool import NullPool
from sqlalchemy.event import listens_for
from sqlalchemy import text

from app.core.config import SQLALCHEMY_DATABASE_URI, SQLALCHEMY_ENGINE_KWARGS

# Determine poolclass from config
_poolclass = SQLALCHEMY_ENGINE_KWARGS.get("poolclass", None) if isinstance(SQLALCHEMY_ENGINE_KWARGS, dict) else None
if _poolclass == "null":
    _poolclass = NullPool

# Create SQLAlchemy engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URI,
    poolclass=_poolclass,
    **{k: v for k, v in SQLALCHEMY_ENGINE_KWARGS.items() if k != "poolclass"},
    echo=False,
)

# Enable WAL mode for SQLite (better concurrency)
@listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Set SQLite pragmas on every new connection."""
    if SQLALCHEMY_DATABASE_URI.startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        # Enable WAL mode for better concurrency
        cursor.execute("PRAGMA journal_mode=WAL")
        # Set busy timeout to handle concurrent access
        cursor.execute("PRAGMA busy_timeout=30000")  # 30 seconds
        # Foreign keys must be enabled every connection
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

# Create declarative base
Base = declarative_base()

# Session factory
from sqlalchemy.orm import sessionmaker, scoped_session

SessionLocal = scoped_session(
    sessionmaker(autocommit=False, autoflush=False, bind=engine)
)


def get_session():
    """Get a new database session."""
    return SessionLocal()


def close_session():
    """Close the current database session."""
    SessionLocal.remove()


def check_db_integrity():
    """Check database integrity for SQLite."""
    if SQLALCHEMY_DATABASE_URI.startswith("sqlite"):
        engine_check = create_engine(SQLALCHEMY_DATABASE_URI)
        with engine_check.connect() as conn:
            result = conn.execute(text("PRAGMA integrity_check"))
            return result.scalar()
    return True


def init_db():
    """Initialize the database by creating all tables."""
    # Import all models to ensure they are registered
    from app.database.Models import User, Medicine, Category, Supplier
    from app.database.Models import Purchase, PurchaseItem
    from app.database.Models import Sale, SaleItem, SalesReturn
    from app.database.Models import ReturnItem, StockMovement
    from app.database.Models import CashSession, Payment, Setting
    from app.database.Models import AuditLog, Role, role_permission

    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully")