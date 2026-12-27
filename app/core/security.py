"""Security utilities for password hashing and authentication."""

import os
import hashlib
import base64
import hmac
from datetime import datetime, timezone

# Try to use argon2-cpp, fall back to built-in
try:
    from argon2 import PasswordHasher
    from argon2.exceptions import VerificationError
    
    # Initialize password hasher
    password_hasher = PasswordHasher()
    HAS_ARGON2 = True
except ImportError:
    HAS_ARGON2 = False
    password_hasher = None


def hash_password(password: str) -> str:
    """
    Hash a password using Argon2.
    
    Args:
        password: Plaintext password
        
    Returns:
        Hashed password string with parameters embedded
        
    Raises:
        ValueError: If Argon2 is not available
    """
    if HAS_ARGON2:
        try:
            return password_hasher.hash(password)
        except Exception as e:
            raise ValueError(f"Password hashing failed: {e}")
    else:
        # Fallback to SHA-256 with salt (NOT recommended for production)
        salt = os.getenv("ARGON2_SALT", "pharmacy_salt_2024").encode('utf-8')
        return hashlib.sha256(password.encode('utf-8') + salt).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        password: Plaintext password to verify
        hashed: Stored hash from database
        
    Returns:
        True if password matches, False otherwise
    """
    if HAS_ARGON2:
        try:
            return password_hasher.verify(hashed, password)
        except VerificationError:
            return False
        except Exception:
            return False
    else:
        # Fallback verification
        salt = os.getenv("ARGON2_SALT", "pharmacy_salt_2024").encode('utf-8')
        expected = hashlib.sha256(password.encode('utf-8') + salt).hexdigest()
        return hmac.compare_digest(expected, hashed)


def generate_salt(length: int = 16) -> bytes:
    """Generate a random salt for password hashing."""
    return os.urandom(length)


def get_password_hash_info(hashed: str) -> dict:
    """
    Extract information from an Argon2 hash.
    
    Args:
        hashed: The full hash string
        
    Returns:
        Dictionary with hash parameters
    """
    if not HAS_ARGON2:
        return {"type": "sha256", "salt": "fallback"}
    
    # Argon2 hash format: $argon2id$v=19$m=65536,t=3,p=4$ salt $hash
    parts = hashed.split('$')
    if len(parts) >= 5:
        return {
            "type": parts[1],  # argon2id or argon2i
            "version": parts[2],  # v=19
            "memory": parts[3],  # m=65536
            "time": parts[4],  # t=3
            "parallelism": parts[5] if len(parts) > 5 else "1"
        }
    return {"type": "unknown"}


def mask_sensitive_data(data: str, visible_chars: int = 4) -> str:
    """
    Mask sensitive data for display (e.g., in logs or UI).
    
    Args:
        data: The original string
        visible_chars: Number of characters to keep visible at the start
        
    Returns:
        Masked string with visible and hidden parts
    """
    if not data or len(data) <= visible_chars:
        return "*" * len(data) if data else data
    return data[:visible_chars] + "*" * (len(data) - visible_chars)


# Audit logging support
class AuditAction:
    """Enumeration of possible audit actions."""
    LOGIN = "login"
    LOGOUT = "logout"
    USER_CREATE = "user_create"
    USER_UPDATE = "user_update"
    USER_DEACTIVATE = "user_deactivate"
    MEDICINE_CREATE = "medicine_create"
    MEDICINE_UPDATE = "medicine_update"
    MEDICINE_DELETE = "medicine_delete"
    BATCH_CREATE = "batch_create"
    BATCH_UPDATE = "batch_update"
    PURCHASE_CREATE = "purchase_create"
    SALE_CREATE = "sale_create"
    SALE_ITEM_UPDATE = "sale_item_update"
    RETURN_CREATE = "return_create"
    SETTINGS_UPDATE = "settings_update"
    BACKUP_CREATE = "backup_create"
    BACKUP_RESTORE = "backup_restore"


def format_audit_log(user_id: int, action: str, table_name: str = None,
                     record_id: int = None, old_value: str = None,
                     new_value: str = None, ip_address: str = None,
                     user_agent: str = None) -> dict:
    """
    Format an audit log entry.
    
    Args:
        user_id: ID of the user performing the action
        action: The audit action type
        table_name: Database table affected
        record_id: ID of the record affected
        old_value: Previous value (if applicable)
        new_value: New value (if applicable)
        ip_address: IP address of the user
        user_agent: User agent string
        
    Returns:
        Dictionary representing the audit log entry
    """
    return {
        "user_id": user_id,
        "action": action,
        "table_name": table_name,
        "record_id": record_id,
        "old_value": old_value,
        "new_value": new_value,
        "ip_address": ip_address,
        "user_agent": user_agent,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }